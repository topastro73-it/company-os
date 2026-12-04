#!/usr/bin/env python3
"""Guardrail degli agenti del core: riga di base, mappa dei rinomini degli agenti, vecchi nomi.

Uso:
    python3 scripts/audit/agent-check.py [--root DIR] [--base | --renames] [--agent NOME ...]

Senza opzioni fa tutto. `--base` controlla la riga di base; `--renames` controlla la mappa
`tools/core/RENAMES-AGENTS` e i vecchi nomi; `--agent` limita il controllo di base ai nomi dati.

Base (ogni cartella di `os/agents/`): `AGENT.md` e `AGENT.en.md` presenti; la prima riga non vuota dopo
il titolo H1 è `**Skill di base:** a, b, …` (EN `**Base skills:** …`); `context-search` è il primo
elemento; nessun nome ripetuto; ogni nome è `os/skills/<n>/SKILL.md` esistente e non è una chiave di
`tools/core/RENAMES` (vecchio nome, rifiutato anche se mappato); l'elenco IT è uguale a quello EN.
Rinomini: `RENAMES-AGENTS` valida (`parse_renames` di `tools/core/sync.py`), nessun vecchio nome è una
cartella di `os/agents/`, ogni nuovo nome lo è; nei file tracciati (esclusi `tools/core/RENAMES-AGENTS`,
changelog, wiki, `.astrocode/`) nessun `agents/<vecchio>`, nessuno slug `` `[<vecchio>] ``, nessun
`/<vecchio> ` e, per i nomi con trattino, nessuna occorrenza a confine di parola.
Exit 0 pulito, 1 con almeno un errore (ognuno nomina l'agente o file:riga).
"""
import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

SKILL_RENAMES_REL = "tools/core/RENAMES"
AGENT_RENAMES_REL = "tools/core/RENAMES-AGENTS"
GREP_EXCLUDE = (AGENT_RENAMES_REL, "system/CHANGELOG.md", "system/CHANGELOG.en.md")
GREP_EXCLUDE_PREFIX = ("system/wiki/", ".astrocode/")
MAX_BYTES = 2 * 1024 * 1024
FIRST = "context-search"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINES = {"AGENT.md": "**Skill di base:** ", "AGENT.en.md": "**Base skills:** "}


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_sync(root):
    sync = root / "tools" / "core" / "sync.py"
    if not sync.is_file():
        sync = Path(__file__).resolve().parents[2] / "tools" / "core" / "sync.py"
    return load_module(sync, "core_sync_mod")


def read_text(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


def base_names(text, prefix, where, errs):
    """Elenco delle skill di base dalla prima riga non vuota dopo l'H1, o None (errore dato)."""
    lines = text.splitlines()
    h1 = next((i for i, ln in enumerate(lines) if re.match(r"^# \S", ln)), None)
    if h1 is None:
        errs.append(f"{where}: titolo H1 assente")
        return None
    line = next((ln for ln in lines[h1 + 1:] if ln.strip()), None)
    if line is None or not line.startswith(prefix.strip()):
        errs.append(f"{where}: riga `{prefix.strip()} …` assente subito sotto il titolo")
        return None
    items = line[len(prefix):].split(", ") if line.startswith(prefix) else None
    if items is None or not all(NAME_RE.match(i) for i in items):
        errs.append(f"{where}: riga di base nel formato sbagliato (elenco `a, b, c` di nomi in chiaro)")
        return None
    return items


def check_base(root, only, errs):
    agents = root / "os" / "agents"
    if not agents.is_dir():
        return
    renames = {}
    rpath = root / SKILL_RENAMES_REL
    if rpath.is_file():
        mod = load_sync(root)
        try:
            renames = mod.parse_renames(rpath.read_text(encoding="utf-8"), SKILL_RENAMES_REL)
        except mod.SyncError as e:
            errs.append(f"{SKILL_RENAMES_REL}: {e}")
    for d in sorted(p for p in agents.iterdir() if p.is_dir()):
        if only and d.name not in only:
            continue
        lists = {}
        for fname, prefix in LINES.items():
            where = f"os/agents/{d.name}/{fname}"
            text = read_text(d / fname)
            if text is None:
                errs.append(f"{where}: file mancante o illeggibile")
                continue
            items = base_names(text, prefix, where, errs)
            if items is None:
                continue
            lists[fname] = items
            if items[0] != FIRST:
                errs.append(f"{where}: `{FIRST}` deve essere il primo elemento della riga di base")
            for name in sorted({i for i in items if items.count(i) > 1}):
                errs.append(f"{where}: `{name}` compare più volte nella riga di base")
            for name in items:
                if name in renames:
                    errs.append(f"{where}: `{name}` è un vecchio nome di skill (ora `{renames[name]}`)")
                elif not (root / "os" / "skills" / name / "SKILL.md").is_file():
                    errs.append(f"{where}: skill `{name}` inesistente (manca os/skills/{name}/SKILL.md)")
        if len(lists) == 2 and lists["AGENT.md"] != lists["AGENT.en.md"]:
            errs.append(f"os/agents/{d.name}: la riga di base di AGENT.md e AGENT.en.md differisce")


def tracked_files(root):
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        return None
    return [r for r in out.split("\0") if r]


def check_renames(root, errs):
    rpath = root / AGENT_RENAMES_REL
    if not rpath.is_file():
        return
    mod = load_sync(root)
    try:
        renames = mod.parse_renames(rpath.read_text(encoding="utf-8"), AGENT_RENAMES_REL)
    except mod.SyncError as e:
        errs.append(f"{AGENT_RENAMES_REL}: {e}")
        return
    agents = root / "os" / "agents"
    for old, new in renames.items():
        if (agents / old).exists():
            errs.append(f"{AGENT_RENAMES_REL}: `{old}` esiste ancora come cartella in os/agents/")
        if not (agents / new).is_dir():
            errs.append(f"{AGENT_RENAMES_REL}: `{new}` (nuovo nome di `{old}`) non è una cartella "
                        "in os/agents/")
    files = tracked_files(root)
    if files is None:
        errs.append("git ls-files non riuscito: serve un repo git per cercare i vecchi nomi")
        return
    pats = []
    for old, new in renames.items():
        e = re.escape(old)
        pats.append((old, new, re.compile(rf"agents/{e}(?:[/`'\") ]|$)")))
        pats.append((old, new, re.compile(rf"`\[{e}\]")))
        pats.append((old, new, re.compile(rf"(?<![\w/.-])/{e}(?: |$)")))
        if "-" in old:
            pats.append((old, new, re.compile(rf"(?<![A-Za-z0-9_]){e}(?![A-Za-z0-9_])")))
    for rel in files:
        if rel in GREP_EXCLUDE or rel.startswith(GREP_EXCLUDE_PREFIX):
            continue
        p = root / rel
        try:
            if not p.is_file() or p.stat().st_size > MAX_BYTES:
                continue
        except OSError:
            continue
        text = read_text(p)
        if text is None:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            hit = set()
            for old, new, rx in pats:
                if old not in hit and rx.search(line):
                    hit.add(old)
                    errs.append(f"{rel}:{n}: vecchio nome di agente `{old}` (ora `{new}`)")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="agent-check.py", allow_abbrev=False,
                                 description="Controlla riga di base, mappa dei rinomini e vecchi "
                                             "nomi degli agenti.")
    ap.add_argument("--root", default=".", help="radice del repo (default: cartella corrente)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--base", action="store_true", help="solo la riga di base")
    g.add_argument("--renames", action="store_true", help="solo mappa dei rinomini e vecchi nomi")
    ap.add_argument("--agent", action="append", default=[], metavar="NOME",
                    help="limita il controllo di base a questo agente (ripetibile)")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    errs = []
    if not args.renames:
        check_base(root, set(args.agent), errs)
    if not args.base:
        check_renames(root, errs)
    if errs:
        print(f"✗ agent-check: {len(errs)} problemi", file=sys.stderr)
        for e in errs:
            print(f"  {e}", file=sys.stderr)
        return 1
    print("✓ agent-check: nessun problema")
    return 0


if __name__ == "__main__":
    sys.exit(main())
