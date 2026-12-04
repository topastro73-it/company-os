#!/usr/bin/env python3
"""Sync del core comune di company-os: un solo MANIFEST, un solo verso (l'istanza tira).

Il core è la lista di file in `tools/core/MANIFEST` (sha256 + percorso, con `# version X.Y.Z`).
Il master è il repo con `config/rag-profile.json` → `"master": true` (company-os). Le istanze
non ricevono push: tirano il core con `--from` e lo verificano con `--check`.

Uso:
    python3 tools/core/sync.py --check
        Il core locale corrisponde al MANIFEST? Exit 1 se manca, è modificato o una voce non è
        valida (e, sul master, se `# version` non è la versione più recente di
        `system/CHANGELOG.md`). Avvisi (exit 0): file extra nelle radici del core,
        `CLAUDE.md` che non cita `os/kernel/core.md`.
    python3 tools/core/sync.py --update-manifest
        Solo sul master: ricostruisce il MANIFEST dai file tracciati da git nelle radici del
        core (meno gli indici che mescolano voci d'istanza). La versione viene dal changelog.
    python3 tools/core/sync.py --from <cartella | URL> [--dry-run] [--force]
                               [--report FILE] [--github-output FILE]
        Tira il core da una cartella locale o da un URL (https://, http://, file://) di un
        archivio .tar.gz del master. Verifica ogni sha256 della sorgente prima di scrivere,
        installa i file in modo atomico, scrive il MANIFEST per ultimo. Non tocca mai
        `config/`, `os/local/`, `CLAUDE.md` né file fuori dal MANIFEST. Rifiuta un downgrade
        senza `--force`. Un file esistente non previsto dal vecchio MANIFEST e diverso dal nuovo
        è un conflitto: viene riportato e sovrascritto (il percorso del core è unico).

Radici del core: `tools/core/`, `tools/rag/`, `tools/hooks/`, `os/agents/`, `os/skills/`,
`os/protocols/`, `os/kernel/`. Il pull ripristina il bit di esecuzione di `tools/core/sync.py`,
`tools/rag/rag-*.py` e `tools/hooks/supervisor.sh`.

Skill rinominate: se la sorgente porta `tools/core/RENAMES` (righe `<vecchio> <nuovo>`), il pull
sposta in `os/skills/<nuovo>/` i file non del core rimasti in `os/skills/<vecchio>/`, avvisa delle
collisioni (mai sovrascrive né cancella) e segnala, senza modificarli, i riferimenti locali ai vecchi
nomi (`os/local/`, `zones/`, `config/`, `CLAUDE.md`, indici). Vedi `os/protocols/sync.md`.

Agenti rinominati: lo stesso meccanismo per `tools/core/RENAMES-AGENTS` e `os/agents/` (ADR-014).
La cartella di destinazione può esistere già (fusione): i file locali si aggiungono, nessun file
del core o già presente viene sovrascritto. Si segnalano anche lo slug `[vecchio]` e il comando
`/vecchio`; il resto è come per le skill.

Altre opzioni: `--root <dir>` (default: radice git della cartella corrente, altrimenti la
cartella corrente), `--report` scrive il corpo di PR in markdown (`core vX.Y.Z`),
`--github-output` appende `changed=true|false` e `version=X.Y.Z`.
Codici di uscita: 0 ok, 1 controllo o regola non rispettati, 2 sorgente o MANIFEST non validi.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path, PurePosixPath

MANIFEST_REL = "tools/core/MANIFEST"
CORE_ROOTS = ("tools/core/", "tools/rag/", "tools/hooks/", "os/agents/", "os/skills/", "os/protocols/", "os/kernel/")
CORE_EXCLUDE = frozenset({
    "os/agents/AGENTS.md", "os/agents/AGENTS.en.md",
    "os/skills/SKILLS.md", "os/skills/SKILLS.en.md",
    "os/protocols/README.md", "os/protocols/README.en.md",
    MANIFEST_REL,
})
FORBIDDEN_PREFIXES = ("config/", "os/local/", ".github/workflows/")
EXEC_FILES = ("tools/core/sync.py", "tools/hooks/supervisor.sh")
EXEC_PATTERN = re.compile(r"^tools/rag/rag-[a-z]+\.py$")
SKIP_PARTS = {"__pycache__"}
RENAMES_REL = "tools/core/RENAMES"
RENAMES_AGENTS_REL = "tools/core/RENAMES-AGENTS"
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REF_EXT = (".md", ".yaml", ".yml", ".json", ".txt", ".sh", ".py")
REF_MAX_BYTES = 1024 * 1024
REF_SCAN_DIRS = ("os/local", "zones", "config")
REF_SCAN_FILES = ("CLAUDE.md", "CLAUDE.en.md")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
CHANGELOG_RE = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.M)


class SyncError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg)
        self.code = code


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def default_root():
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True, check=True).stdout.strip()
        if out:
            return Path(out)
    except (OSError, subprocess.CalledProcessError):
        pass
    return Path.cwd()


def is_master(root):
    try:
        data = json.loads((Path(root) / "config" / "rag-profile.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and data.get("master") is True


def changelog_version(root):
    p = Path(root) / "system" / "CHANGELOG.md"
    try:
        m = CHANGELOG_RE.search(p.read_text(encoding="utf-8"))
    except OSError:
        m = None
    if not m:
        raise SyncError("system/CHANGELOG.md: nessuna voce `## [X.Y.Z]` trovata")
    return m.group(1)


def vkey(version):
    return tuple(int(x) for x in version.split("."))


def validate_entry(rel):
    """Messaggio d'errore se la voce del MANIFEST non è accettabile, altrimenti None."""
    if not rel or rel != rel.strip():
        return "percorso vuoto o con spazi ai bordi"
    if rel.startswith("/") or re.match(r"^[A-Za-z]:", rel) or "\\" in rel:
        return "percorso assoluto o con separatori non POSIX"
    parts = PurePosixPath(rel).parts
    if any(p in ("..", ".", "") for p in parts):
        return "percorso con `..` o `.`"
    if rel.startswith(FORBIDDEN_PREFIXES):
        return "percorso in una zona che il sync non tocca mai"
    if not rel.startswith(CORE_ROOTS):
        return "percorso fuori dalle radici del core"
    return None


def parse_manifest(text, label="MANIFEST"):
    """Ritorna (versione, {percorso: sha256}). Solleva SyncError(code=2) se non valido."""
    version, entries, seen = None, {}, {}
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("# version "):
            version = line.split()[-1]
            continue
        if not line.strip() or line.startswith("#"):
            continue
        bits = line.split(None, 1)
        if len(bits) != 2 or not SHA_RE.match(bits[0]):
            raise SyncError(f"{label} riga {n}: voce non valida: {line!r}", 2)
        digest, rel = bits[0], bits[1].rstrip("\n")
        err = validate_entry(rel)
        if err:
            raise SyncError(f"{label}: voce rifiutata `{rel}`: {err}", 2)
        if rel in entries:
            raise SyncError(f"{label}: voce duplicata `{rel}`", 2)
        if rel.lower() in seen:
            raise SyncError(f"{label}: voci che differiscono solo per maiuscole: "
                            f"`{seen[rel.lower()]}` e `{rel}`", 2)
        seen[rel.lower()] = rel
        entries[rel] = digest
    if not version or not re.match(r"^\d+\.\d+\.\d+$", version):
        raise SyncError(f"{label}: manca la riga `# version X.Y.Z`", 2)
    return version, entries


def parse_renames(text, label="RENAMES"):
    """Ritorna {vecchio: nuovo} dalla mappa dei rinomini. Solleva SyncError(code=2) se non valida.

    Righe `<vecchio> <nuovo>`; commenti `#` e righe vuote ammessi. Slug validi, vecchio ≠ nuovo,
    nessun vecchio e nessun nuovo ripetuto, nessun nuovo che sia anche un vecchio (niente catene).
    """
    out, news = {}, set()
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        bits = line.split()
        if len(bits) != 2:
            raise SyncError(f"{label} riga {n}: attese due colonne `<vecchio> <nuovo>`: {line!r}", 2)
        old, new = bits
        for slug in (old, new):
            if not SLUG_RE.match(slug) or len(slug) > 64:
                raise SyncError(f"{label} riga {n}: nome non valido `{slug}`", 2)
        if old == new:
            raise SyncError(f"{label} riga {n}: `{old}` rinominato in se stesso", 2)
        if old in out:
            raise SyncError(f"{label} riga {n}: vecchio nome ripetuto `{old}`", 2)
        if new in news:
            raise SyncError(f"{label} riga {n}: nuovo nome ripetuto `{new}`", 2)
        out[old] = new
        news.add(new)
    for old, new in out.items():
        if new in out:
            raise SyncError(f"{label}: catena `{old}` → `{new}` → `{out[new]}`: "
                            "aggiorna la riga al nome finale", 2)
    return out


def plan_moves(root, kind, renames, old_entries, new_entries):
    """Pianifica lo spostamento dei file non del core dalle vecchie cartelle alle nuove.

    `kind` è `skills` o `agents` (cartella `os/<kind>/`). Ritorna (spostamenti
    [(src_rel, dst_rel)], avvisi)."""
    root = Path(root)
    moves, warnings, taken = [], [], set()
    for old, new in renames.items():
        old_dir = root / "os" / kind / old
        if not old_dir.is_dir():
            continue
        if (root / "os" / "local" / kind / new).is_dir():
            warnings.append(f"os/local/{kind}/{new}/ esiste: la versione locale ombreggia "
                            f"quella del core (ex `{old}`)")
        for dirpath, dirs, files in os.walk(old_dir):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS)
            for f in sorted(files):
                src = Path(dirpath, f)
                rel = src.relative_to(root).as_posix()
                if rel in old_entries or src.is_symlink() or not src.is_file():
                    continue  # i file del core seguono la logica di rimozione
                dst = f"os/{kind}/{new}/" + src.relative_to(old_dir).as_posix()
                if dst in new_entries or dst in taken or (root / dst).exists():
                    warnings.append(f"collisione: {rel} non spostato, esiste già {dst}")
                    continue
                taken.add(dst)
                moves.append((rel, dst))
    return moves, warnings


def scan_old_references(root, renames, agent_renames=None):
    """Righe di file locali che citano un vecchio nome di skill o di agente.

    Ritorna [(file, riga, vecchio, nuovo)]."""
    root = Path(root)
    agent_renames = agent_renames or {}
    if not renames and not agent_renames:
        return []
    pats = []
    for old, new in renames.items():
        e = re.escape(old)
        pats.append((old, new, re.compile(rf"skills/{e}(?![a-z0-9-])")))
        if "-" in old:
            pats.append((old, new, re.compile(rf"(?<![a-z0-9-]){e}(?![a-z0-9-])")))
    for old, new in agent_renames.items():
        e = re.escape(old)
        pats.append((old, new, re.compile(rf"agents/{e}(?![a-z0-9-])")))
        pats.append((old, new, re.compile(rf"\[{e}\]")))
        pats.append((old, new, re.compile(rf"(?<![\w/-])/{e}(?![\w-])")))
        if "-" in old:
            pats.append((old, new, re.compile(rf"(?<![a-z0-9-]){e}(?![a-z0-9-])")))
    cands = []
    for rel in REF_SCAN_FILES:
        cands.append(root / rel)
    for base in REF_SCAN_DIRS:
        for dirpath, dirs, files in os.walk(root / base):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS)
            for f in sorted(files):
                cands.append(Path(dirpath, f))
    for d, prefixes in (("os/skills", ("SKILLS",)), ("os/agents", ("AGENTS",))):
        base = root / d
        if base.is_dir():
            cands += sorted(p for p in base.iterdir() if p.name.startswith(prefixes) and p.is_file())
    found, seen = [], set()
    for p in cands:
        try:
            rel = p.relative_to(root).as_posix()
        except ValueError:
            continue
        if rel in seen or not p.is_file() or p.is_symlink() or not rel.endswith(REF_EXT):
            continue
        seen.add(rel)
        if rel.startswith("config/") and rel.endswith((".example.yaml", ".example.yml")):
            continue
        try:
            if p.stat().st_size > REF_MAX_BYTES:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            hit = set()
            for old, new, rx in pats:
                if old not in hit and rx.search(line):
                    hit.add(old)
                    found.append((rel, n, old, new))
    return found


def read_local_manifest(root):
    p = Path(root) / MANIFEST_REL
    try:
        text = p.read_text(encoding="utf-8")
    except OSError:
        return None, None, None
    version, entries = parse_manifest(text, MANIFEST_REL)
    return version, entries, text


def core_files_on_disk(root):
    root = Path(root)
    out = []
    for r in CORE_ROOTS:
        base = root / r
        for dirpath, dirs, files in os.walk(base):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS)
            for f in files:
                if f.endswith((".pyc", ".pyo")):
                    continue
                out.append(Path(dirpath, f).relative_to(root).as_posix())
    return sorted(out)


# --- --check ------------------------------------------------------------------------------

def do_check(root):
    root = Path(root)
    try:
        version, entries, _ = read_local_manifest(root)
    except SyncError as e:
        print(f"✗ {e}", file=sys.stderr)
        return 1
    if entries is None:
        print(f"✗ manca {MANIFEST_REL}: il core non è installato (usa --from)", file=sys.stderr)
        return 1
    problems, warnings = [], []
    for rel, digest in sorted(entries.items()):
        p = root / rel
        if not p.is_file():
            problems.append(f"mancante: {rel}")
        elif sha256_file(p) != digest:
            problems.append(f"modificato: {rel}")
    if is_master(root):
        try:
            cv = changelog_version(root)
            if cv != version:
                problems.append(f"versione: MANIFEST {version} ≠ system/CHANGELOG.md {cv} "
                                "(lancia --update-manifest)")
        except SyncError as e:
            problems.append(str(e))
    for rel in core_files_on_disk(root):
        if rel not in entries and rel not in CORE_EXCLUDE:
            warnings.append(f"file del core non nel MANIFEST (proprio dell'istanza?): {rel}")
    claude = root / "CLAUDE.md"
    if claude.is_file() and "os/kernel/core.md" not in claude.read_text(encoding="utf-8",
                                                                         errors="replace"):
        warnings.append("CLAUDE.md non cita os/kernel/core.md")
    for w in warnings:
        print(f"! avviso: {w}")
    if problems:
        print("✗ core diverso dal MANIFEST:", file=sys.stderr)
        for pr in problems:
            print(f"  {pr}", file=sys.stderr)
        print("  Le correzioni si fanno nel master; nelle istanze si ripristina con --from.",
              file=sys.stderr)
        return 1
    print(f"✓ core v{version}: identico al MANIFEST ({len(entries)} file)")
    return 0


# --- --update-manifest --------------------------------------------------------------------

def do_update_manifest(root):
    root = Path(root)
    if not is_master(root):
        raise SyncError("--update-manifest solo nel master (config/rag-profile.json con "
                        "\"master\": true): qui il core è una copia.")
    version = changelog_version(root)
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True,
                             check=True).stdout.decode("utf-8")
    except (OSError, subprocess.CalledProcessError) as e:
        raise SyncError(f"git ls-files non riuscito in {root}: {e}")
    rels = []
    for rel in out.split("\0"):
        if not rel or not rel.startswith(CORE_ROOTS) or rel in CORE_EXCLUDE:
            continue
        if SKIP_PARTS & set(rel.split("/")) or rel.endswith((".pyc", ".pyo")):
            continue
        if not (root / rel).is_file():
            continue
        rels.append(rel)
    rels.sort()
    lines = ["# MANIFEST del core comune di company-os. Generato da tools/core/sync.py: non editare "
             "a mano.",
             "# Un solo MANIFEST, una sola versione (system/CHANGELOG.md). Vedi ADR-004 e ADR-008.",
             f"# version {version}"]
    lines += [f"{sha256_file(root / rel)}  {rel}" for rel in rels]
    text = "\n".join(lines) + "\n"
    parse_manifest(text, "MANIFEST generato")  # rifiuta voci non valide prima di scrivere
    target = root / MANIFEST_REL
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    print(f"✓ MANIFEST aggiornato: core v{version}, {len(rels)} file")
    return 0


# --- --from -------------------------------------------------------------------------------

def _safe_extract(tar_path, dest):
    dest = Path(dest)
    with tarfile.open(tar_path, "r:*") as tf:
        for m in tf.getmembers():
            name = m.name
            parts = PurePosixPath(name).parts
            if name.startswith("/") or ".." in parts or re.match(r"^[A-Za-z]:", name):
                raise SyncError(f"archivio rifiutato: percorso non sicuro `{name}`", 2)
            if m.isdir():
                (dest / name).mkdir(parents=True, exist_ok=True)
            elif m.isreg():
                target = dest / name
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(m)
                with open(target, "wb") as f:
                    shutil.copyfileobj(src, f)
            else:
                raise SyncError(f"archivio rifiutato: membro non ammesso `{name}` "
                                "(link, dispositivi)", 2)


def _find_source_root(base):
    base = Path(base)
    if (base / MANIFEST_REL).is_file():
        return base
    kids = [k for k in base.iterdir() if k.is_dir()]
    if len(kids) == 1 and (kids[0] / MANIFEST_REL).is_file():
        return kids[0]
    raise SyncError(f"la sorgente non contiene {MANIFEST_REL}", 2)


def resolve_source(spec, workdir):
    """Cartella locale con la sorgente: copia un percorso, oppure scarica ed estrae un URL."""
    if re.match(r"^(https?|file)://", spec):
        archive = Path(workdir) / "core.tar.gz"
        try:
            with urllib.request.urlopen(spec, timeout=60) as resp, open(archive, "wb") as f:
                shutil.copyfileobj(resp, f)
        except (OSError, ValueError) as e:
            raise SyncError(f"download non riuscito da {spec}: {e}", 2)
        out = Path(workdir) / "extracted"
        out.mkdir()
        try:
            _safe_extract(archive, out)
        except tarfile.TarError as e:
            raise SyncError(f"archivio non valido: {e}", 2)
        return _find_source_root(out)
    p = Path(spec)
    if not p.is_dir():
        raise SyncError(f"sorgente non trovata: {spec}", 2)
    return _find_source_root(p)


def wants_exec(rel):
    return rel in EXEC_FILES or bool(EXEC_PATTERN.match(rel))


def atomic_write(path, data, executable=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".sync-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o755 if executable else 0o644)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def do_pull(root, spec, dry_run, force, report, github_output):
    root = Path(root)
    if is_master(root):
        raise SyncError("il master non tira il core: è lui la sorgente (--from non ammesso).")
    old_version, old_entries, old_text = read_local_manifest(root)
    old_entries = old_entries or {}
    with tempfile.TemporaryDirectory() as work:
        src = resolve_source(spec, work)
        new_text = (src / MANIFEST_REL).read_text(encoding="utf-8")
        new_version, new_entries = parse_manifest(new_text, "MANIFEST della sorgente")
        payload = {}
        for rel, digest in sorted(new_entries.items()):
            p = src / rel
            if not p.is_file():
                raise SyncError(f"sorgente incoerente: manca {rel}", 2)
            data = p.read_bytes()
            if sha256_bytes(data) != digest:
                raise SyncError(f"sorgente incoerente: sha256 diverso dal MANIFEST per {rel}", 2)
            payload[rel] = data
        renames = {}
        if (src / RENAMES_REL).is_file():
            if RENAMES_REL not in new_entries:
                raise SyncError(f"sorgente incoerente: {RENAMES_REL} non è nel MANIFEST", 2)
            renames = parse_renames((src / RENAMES_REL).read_text(encoding="utf-8"),
                                    "RENAMES della sorgente")
        agent_renames = {}
        if (src / RENAMES_AGENTS_REL).is_file():
            if RENAMES_AGENTS_REL not in new_entries:
                raise SyncError(f"sorgente incoerente: {RENAMES_AGENTS_REL} non è nel MANIFEST", 2)
            agent_renames = parse_renames(
                (src / RENAMES_AGENTS_REL).read_text(encoding="utf-8"),
                "RENAMES-AGENTS della sorgente")
        if old_version and vkey(new_version) < vkey(old_version) and not force:
            raise SyncError(f"downgrade rifiutato: sorgente v{new_version} < locale "
                            f"v{old_version} (usa --force)")
        added, updated, removed, conflicts, warnings = [], [], [], [], []
        for rel, data in payload.items():
            p = root / rel
            if not p.is_file():
                added.append(rel)
            elif sha256_file(p) != new_entries[rel]:
                (updated if rel in old_entries else conflicts).append(rel)
        for rel, digest in sorted(old_entries.items()):
            if rel in new_entries:
                continue
            p = root / rel
            if not p.is_file():
                continue
            if sha256_file(p) == digest:
                removed.append(rel)
            else:
                warnings.append(f"{rel}: tolto dal core ma modificato in locale, resta dov'è")
        skill_moves, move_warnings = plan_moves(root, "skills", renames, old_entries, new_entries)
        warnings += move_warnings
        agent_moves, agent_warnings = plan_moves(root, "agents", agent_renames, old_entries,
                                                 new_entries)
        moves = skill_moves + agent_moves
        refs = scan_old_references(root, renames, agent_renames)
        manifest_changed = old_text != new_text
        changed = bool(added or updated or removed or conflicts or moves or manifest_changed)
        if changed and not (added or updated or removed or conflicts or moves):
            print("(cambia solo il MANIFEST)")
        print_summary(new_version, added, updated, removed, conflicts, warnings, changed, dry_run,
                      skill_moves, refs, agent_moves, agent_warnings)
        if not dry_run:
            for rel in new_entries:  # ripristina il bit eseguibile anche a contenuto invariato
                p = root / rel
                if wants_exec(rel) and p.is_file() and rel not in added + updated + conflicts:
                    mode = p.stat().st_mode
                    if not mode & stat.S_IXUSR:
                        p.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
                        print(f"bit eseguibile ripristinato: {rel}")
        if changed and not dry_run:
            for rel in added + updated + conflicts:
                atomic_write(root / rel, payload[rel], wants_exec(rel))
            for src_rel, dst_rel in moves:
                atomic_write(root / dst_rel, (root / src_rel).read_bytes(), False)
                (root / src_rel).unlink()
            for rel in removed:
                (root / rel).unlink()
                prune_empty_dirs(root, (root / rel).parent)
            for src_rel, _ in moves:
                prune_empty_dirs(root, (root / src_rel).parent)
            atomic_write(root / MANIFEST_REL, new_text.encode("utf-8"))
        if not dry_run:
            if report and (changed or refs):
                Path(report).write_text(render_report(new_version, added, updated, removed,
                                                      conflicts, warnings, skill_moves, refs,
                                                      agent_moves, agent_warnings),
                                        encoding="utf-8")
            if github_output:
                with open(github_output, "a", encoding="utf-8") as f:
                    f.write(f"changed={'true' if changed else 'false'}\nversion={new_version}\n")
    return 0


def prune_empty_dirs(root, d):
    d = Path(d)
    while d != root and d.is_dir() and not any(d.iterdir()):
        d.rmdir()
        d = d.parent


def print_summary(version, added, updated, removed, conflicts, warnings, changed, dry_run,
                  moves=(), refs=(), agent_moves=(), agent_warnings=()):
    prefix = "[dry-run] " if dry_run else ""
    print(f"{prefix}core v{version}")
    if not changed:
        print("nessun cambiamento")
        for w in warnings:
            print(f"! avviso: {w}")
        print_agent_moves(agent_moves, agent_warnings)
        if refs:
            print_refs(refs)
        return
    for title, items in (("aggiunti", added), ("aggiornati", updated), ("rimossi", removed),
                         ("conflitti (sovrascritti)", conflicts)):
        if items:
            print(f"{title}:")
            for rel in items:
                print(f"  {rel}")
    if moves:
        print("Rinomini (file locali spostati nella cartella nuova):")
        for a, b in moves:
            print(f"  {a} → {b}")
    for w in warnings:
        print(f"! avviso: {w}")
    print_agent_moves(agent_moves, agent_warnings)
    if refs:
        print_refs(refs)


def print_agent_moves(moves, warnings):
    if moves:
        print("Agenti rinominati (file locali spostati nella cartella nuova):")
        for a, b in moves:
            print(f"  {a} → {b}")
    for w in warnings:
        print(f"! avviso: {w}")


def print_refs(refs):
    print("Riferimenti ai vecchi nomi da sistemare a mano:")
    for rel, n, old, new in refs:
        print(f"  {rel}:{n}: {old} → {new}")


def render_report(version, added, updated, removed, conflicts, warnings, moves=(), refs=(),
                  agent_moves=(), agent_warnings=()):
    out = [f"# core v{version}", "",
           "Aggiornamento del core comune tirato dal master con `tools/core/sync.py --from`.", ""]
    for title, items in (("Aggiunti", added), ("Aggiornati", updated), ("Rimossi", removed),
                         ("Conflitti (file d'istanza sovrascritti: rivedere)", conflicts),
                         ("Avvisi", warnings)):
        if items:
            out.append(f"## {title}")
            out += [f"- `{i}`" if title != "Avvisi" else f"- {i}" for i in items]
            out.append("")
    if moves:
        out.append("## Rinomini")
        out += [f"- `{a}` → `{b}`" for a, b in moves]
        out.append("")
    if agent_moves:
        out.append("## Agenti rinominati")
        out += [f"- `{a}` → `{b}`" for a, b in agent_moves]
        out += [f"- {w}" for w in agent_warnings]
        out.append("")
    elif agent_warnings:
        out.append("## Avvisi (agenti)")
        out += [f"- {w}" for w in agent_warnings]
        out.append("")
    if refs:
        out.append("## Riferimenti ai vecchi nomi da sistemare a mano")
        out += [f"- `{rel}:{n}`: {old} → {new}" for rel, n, old, new in refs]
        out.append("")
    return "\n".join(out)


def build_parser():
    ap = argparse.ArgumentParser(
        prog="sync.py", allow_abbrev=False,
        description="Sync del core comune: l'istanza tira dal master (--from), verifica "
                    "(--check); il master rigenera il MANIFEST (--update-manifest).")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="verifica il core contro il MANIFEST")
    g.add_argument("--update-manifest", action="store_true", help="solo master: rigenera il MANIFEST")
    g.add_argument("--from", dest="source", metavar="CARTELLA|URL",
                   help="tira il core da una cartella o da un URL .tar.gz")
    ap.add_argument("--root", help="radice del repo (default: radice git della cartella corrente)")
    ap.add_argument("--dry-run", action="store_true", help="con --from: elenca senza scrivere")
    ap.add_argument("--force", action="store_true", help="con --from: ammette un downgrade")
    ap.add_argument("--report", metavar="FILE", help="con --from: scrive il corpo PR in markdown")
    ap.add_argument("--github-output", metavar="FILE", help="con --from: appende changed= e version=")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve() if args.root else default_root()
    try:
        if args.check:
            return do_check(root)
        if args.update_manifest:
            return do_update_manifest(root)
        return do_pull(root, args.source, args.dry_run, args.force, args.report, args.github_output)
    except SyncError as e:
        print(f"✗ {e}", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
