#!/usr/bin/env python3
"""Guardrail delle skill del core: frontmatter, completezza dei file interni, vecchi nomi.

Uso:
    python3 scripts/audit/skill-check.py [--root DIR] [--renames | --frontmatter] [--skill NOME ...]

Senza opzioni fa tutto. `--frontmatter` controlla frontmatter e completezza; `--renames` controlla la
mappa `tools/core/RENAMES` e i vecchi nomi; `--skill` limita il controllo delle skill ai nomi dati.

Frontmatter (ogni `os/skills/<n>/SKILL.md`): solo `name`, `description`, `ambito`; `name` = cartella e
regole di nome; `description` su una riga tra doppi apici, `IT: … EN: …`, ogni parte ≥ 150 caratteri
con almeno 3 parole funzione della lingua e più di quelle dell'altra, totale ≤ 1024, senza `"`, `\\`, `<`, `>`; `ambito` dalla
lista chiusa; `SKILL.en.md` presente con lo stesso frontmatter; nessun `SKILL.md` oltre il primo livello.
Completezza: ogni riferimento a `references/`, `commands/`, `assets/` apre un file esistente e ogni
file di quelle cartelle è citato da un altro file della skill (per percorso o per nome senza estensione).
Rinomini: mappa valida (`parse_renames` di `tools/core/sync.py`), nessun vecchio nome come cartella,
ogni nuovo nome una cartella, nessun vecchio nome nei file tracciati (esclusi `tools/core/RENAMES`,
changelog, wiki, `.astrocode/`).
Exit 0 pulito, 1 con almeno un errore (ognuno nomina la skill o file:riga).
"""
import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

AMBITI = ("scrittura", "organizzazione", "sistema", "vendite", "finanza", "prodotto-dati",
          "compliance", "strumenti")
ALLOWED_KEYS = {"name", "description", "ambito"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
BAD_NAME_PARTS = ("claude", "anthropic")
BAD_NAME_TOKENS = {"controllo", "ricerca", "contesto", "fatture"}
MAX_DESC, MIN_PART = 1024, 150
# parole funzione non ambigue (niente `per`, `a`, `in`, `e`: valgono in entrambe le lingue)
FUNC_IT = re.compile(r"\b(il|lo|la|le|gli|un|una|che|di|del|della|dei|delle|nel|nella|con|non|sono|"
                     r"come|quando|alla|al|da|si|più)\b", re.I)
FUNC_EN = re.compile(r"\b(the|and|for|to|with|of|is|are|when|that|this|from|your|you|it|as|or|by)\b", re.I)
MIN_FUNC = 3
SUBDIRS = ("references", "commands", "assets")
REF_RE = re.compile(r"^(?:\.{1,2}/)*((?:references|commands|assets)/\S+)$")
RENAMES_REL = "tools/core/RENAMES"
GREP_EXCLUDE = (RENAMES_REL, "system/CHANGELOG.md", "system/CHANGELOG.en.md")
GREP_EXCLUDE_PREFIX = ("system/wiki/", ".astrocode/")
MAX_BYTES = 2 * 1024 * 1024


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_text(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


def raw_frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    return m.group(1) if m else None


def check_name(name, errs, who):
    if not NAME_RE.match(name):
        errs.append(f"{who}: nome non valido `{name}` (kebab-case minuscolo)")
    if len(name) > 64:
        errs.append(f"{who}: nome oltre 64 caratteri")
    for bad in BAD_NAME_PARTS:
        if bad in name:
            errs.append(f"{who}: il nome contiene `{bad}`")
    for tok in name.split("-"):
        if tok in BAD_NAME_TOKENS:
            errs.append(f"{who}: il nome contiene il token italiano `{tok}`")


def check_description(raw_fm, desc, errs, who):
    line = next((l for l in raw_fm.splitlines() if l.startswith("description:")), None)
    if desc is None or line is None:
        errs.append(f"{who}: description assente")
        return
    value = line.partition(":")[2].strip()
    if not (len(value) >= 2 and value[0] == value[-1] == '"'):
        errs.append(f"{who}: description non tra doppi apici su una riga")
    if len(desc) > MAX_DESC:
        errs.append(f"{who}: description di {len(desc)} caratteri (massimo {MAX_DESC})")
    for ch in '"\\<>':
        if ch in desc:
            errs.append(f"{who}: description contiene `{ch}`")
    if " EN: " not in desc:
        errs.append(f"{who}: description senza parte EN (` EN: `)")
    elif desc.count(" EN: ") != 1:
        errs.append(f"{who}: description con più di una parte EN")
    if not desc.startswith("IT: "):
        errs.append(f"{who}: description senza parte IT (deve cominciare con `IT: `)")
    if desc.startswith("IT: ") and desc.count(" EN: ") == 1:
        it, en = desc[4:].split(" EN: ")
        for label, part, func, other in (("IT", it, FUNC_IT, FUNC_EN), ("EN", en, FUNC_EN, FUNC_IT)):
            if len(part.strip()) < MIN_PART:
                errs.append(f"{who}: parte {label} di {len(part.strip())} caratteri (minimo {MIN_PART})")
            elif len(func.findall(part)) < MIN_FUNC or len(func.findall(part)) <= len(other.findall(part)):
                errs.append(f"{who}: la parte {label} non sembra scritta in {label}")


def check_frontmatter(skill_dir, pf, errs):
    name = skill_dir.name
    who = f"{skill_dir.parent.name}/{name}"
    md, en = skill_dir / "SKILL.md", skill_dir / "SKILL.en.md"
    check_name(name, errs, who)
    text = read_text(md)
    if text is None:
        errs.append(f"{who}: manca SKILL.md")
        return
    raw = raw_frontmatter(text)
    fm = pf(text) if raw is not None else None
    if fm is None:
        errs.append(f"{who}/SKILL.md: frontmatter assente")
        return
    extra = sorted(set(fm) - ALLOWED_KEYS)
    if extra:
        errs.append(f"{who}/SKILL.md: chiavi non ammesse nel frontmatter: {', '.join(extra)}")
    if fm.get("name") != name:
        errs.append(f"{who}/SKILL.md: `name` (`{fm.get('name')}`) diverso dalla cartella")
    ambito = fm.get("ambito")
    if ambito is None:
        errs.append(f"{who}/SKILL.md: `ambito` assente")
    elif ambito not in AMBITI:
        errs.append(f"{who}/SKILL.md: `ambito` `{ambito}` fuori dalla lista ({', '.join(AMBITI)})")
    check_description(raw, fm.get("description"), errs, f"{who}/SKILL.md")
    en_text = read_text(en)
    if en_text is None:
        errs.append(f"{who}: manca SKILL.en.md")
    else:
        en_raw = raw_frontmatter(en_text)
        en_fm = pf(en_text) if en_raw is not None else None
        if en_fm is None:
            errs.append(f"{who}/SKILL.en.md: frontmatter assente")
        elif en_fm != fm:
            errs.append(f"{who}: frontmatter di SKILL.en.md diverso da SKILL.md")


def skill_files(skill_dir):
    return sorted(p for p in skill_dir.rglob("*") if p.is_file())


def stem_of(rel):
    base = rel.rsplit("/", 1)[-1]
    for suf in (".en.md", ".md"):
        if base.endswith(suf):
            return base[: -len(suf)]
    return base.rsplit(".", 1)[0] if "." in base else base


def twin_key(rel):
    return rel[: -len(".en.md")] + ".md" if rel.endswith(".en.md") else rel


def check_completeness(skill_dir, errs):
    who = f"{skill_dir.parent.name}/{skill_dir.name}"
    files = skill_files(skill_dir)
    texts = {}
    for p in files:
        t = read_text(p)
        if t is not None:
            texts[p.relative_to(skill_dir).as_posix()] = t
    # riferimenti che devono aprire un file
    for rel, text in texts.items():
        for n, line in enumerate(text.splitlines(), 1):
            cands = re.findall(r"`([^`]+)`", line) + re.findall(r"\]\(([^)\s]+)\)", line)
            for c in cands:
                c = c.split("#")[0].rstrip(".,;:")
                m = REF_RE.match(c)
                if not m or re.search(r"[<>{}*$|]", c):
                    continue
                target = m.group(1)
                # relativo alla radice della skill o alla cartella del file che cita
                here = (skill_dir / rel).parent
                if not ((skill_dir / target.rstrip("/")).exists() or (here / target.rstrip("/")).exists()):
                    errs.append(f"{who}/{rel}:{n}: riferimento a `{target}` che non esiste")
    # file che nessuno cita
    for p in files:
        rel = p.relative_to(skill_dir).as_posix()
        if rel.split("/")[0] not in SUBDIRS or "/" not in rel:
            continue
        key = twin_key(rel)
        stem = stem_of(rel)
        rx = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(stem) + r"(?![A-Za-z0-9_-])")
        cited = False
        for other, text in texts.items():
            if twin_key(other) == key:
                continue
            if key in text or rel in text or rx.search(text):
                cited = True
                break
        if not cited:
            errs.append(f"{who}/{rel}: file non citato da nessun altro file della skill")


def check_skills(root, only, errs):
    base = root / "os" / "skills"
    if not base.is_dir():
        return
    pf = load_module(root / "tools" / "core" / "skills-index.py", "skills_index_mod").parse_frontmatter \
        if (root / "tools" / "core" / "skills-index.py").is_file() else \
        load_module(Path(__file__).resolve().parents[2] / "tools" / "core" / "skills-index.py",
                    "skills_index_mod").parse_frontmatter
    dirs = sorted(p for p in base.iterdir() if p.is_dir())
    for name in only:
        if not (base / name).is_dir():
            errs.append(f"{name}: skill inesistente in os/skills/")
    for d in dirs:
        if only and d.name not in only:
            continue
        check_frontmatter(d, pf, errs)
        check_completeness(d, errs)
        for deep in d.rglob("SKILL.md"):
            if deep.parent != d:
                errs.append(f"{deep.relative_to(root).as_posix()}: SKILL.md oltre il primo livello")


def tracked_files(root):
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True,
                             check=True).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        return None
    return [r for r in out.split("\0") if r]


def check_renames(root, errs):
    rpath = root / RENAMES_REL
    if not rpath.is_file():
        return
    sync = root / "tools" / "core" / "sync.py"
    if not sync.is_file():
        sync = Path(__file__).resolve().parents[2] / "tools" / "core" / "sync.py"
    mod = load_module(sync, "core_sync_mod")
    try:
        renames = mod.parse_renames(rpath.read_text(encoding="utf-8"), RENAMES_REL)
    except mod.SyncError as e:
        errs.append(f"{RENAMES_REL}: {e}")
        return
    skills = root / "os" / "skills"
    for old, new in renames.items():
        if (skills / old).exists():
            errs.append(f"{RENAMES_REL}: `{old}` esiste ancora come cartella in os/skills/")
        if not (skills / new).is_dir():
            errs.append(f"{RENAMES_REL}: `{new}` (nuovo nome di `{old}`) non è una cartella in os/skills/")
    files = tracked_files(root)
    if files is None:
        errs.append("git ls-files non riuscito: serve un repo git per cercare i vecchi nomi")
        return
    pats = []
    for old, new in renames.items():
        e = re.escape(old)
        pats.append((old, new, re.compile(rf"skills/{e}(?:[/`'\") ]|$)")))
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
                    errs.append(f"{rel}:{n}: vecchio nome di skill `{old}` (ora `{new}`)")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="skill-check.py", allow_abbrev=False,
                                 description="Controlla frontmatter, completezza e vecchi nomi delle skill.")
    ap.add_argument("--root", default=".", help="radice del repo (default: cartella corrente)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--renames", action="store_true", help="solo mappa dei rinomini e vecchi nomi")
    g.add_argument("--frontmatter", action="store_true", help="solo frontmatter e completezza")
    ap.add_argument("--skill", action="append", default=[], metavar="NOME",
                    help="limita il controllo delle skill a questo nome (ripetibile)")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    errs = []
    if not args.renames:
        check_skills(root, set(args.skill), errs)
    if not args.frontmatter:
        check_renames(root, errs)
    if errs:
        print(f"✗ skill-check: {len(errs)} problemi", file=sys.stderr)
        for e in errs:
            print(f"  {e}", file=sys.stderr)
        return 1
    print("✓ skill-check: nessun problema")
    return 0


if __name__ == "__main__":
    sys.exit(main())
