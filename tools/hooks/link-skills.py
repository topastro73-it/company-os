#!/usr/bin/env python3
"""Collega le skill del core e locali in `.claude/skills/`, dove Claude Code le carica.

Per ogni `os/skills/<n>/SKILL.md` e `os/local/skills/<n>/SKILL.md` crea `.claude/skills/<n>` come
link simbolico relativo (`../../os/skills/<n>`). Se una skill compare in entrambe le cartelle vince
la locale, con un avviso. Il core non dipende da `tools/osctl/`: solo libreria standard.

Uso:
    python3 tools/hooks/link-skills.py [--root DIR] [--copy] [--check] [--quiet]

    --root DIR   radice dell'istanza (default: cartella corrente)
    --copy       copia le cartelle invece di creare link (default su Windows, o se il link fallisce)
    --check      non scrive: elenca cosa farebbe; exit 1 se una skill non ha un SKILL.md leggibile
                 o ha `name` nel frontmatter diverso dalla cartella
                 (una skill con `name` diverso dalla cartella non è mai collegata: avviso, exit 0)
    --quiet      non stampa nulla se non cambia nulla; altrimenti una riga di sintesi e gli avvisi

Gestisce solo le voci sue: link che puntano dentro `os/skills/` o `os/local/skills/` e copie con il
marcatore `.claude/skills/<n>/.company-os-skill` (contiene il percorso sorgente). Toglie i propri link
rotti e le proprie copie senza sorgente; non tocca mai una voce non sua (avviso se ha il nome di una
skill). `.claude/skills/` è dell'istanza: fuori da git e dal MANIFEST.
Codici di uscita: 0 ok, 1 controllo (`--check`) non superato.
"""
import argparse
import os
import posixpath
import re
import shutil
import sys
from pathlib import Path

MARKER = ".company-os-skill"
SOURCES = (("os/skills", False), ("os/local/skills", True))
NAME_RE = re.compile(r"^name:\s*(.*?)\s*$", re.M)


def frontmatter_name(skill_md):
    """Valore di `name` nel frontmatter, o None (lettura minima per regex)."""
    try:
        text = Path(skill_md).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return None
    n = NAME_RE.search(m.group(1))
    if not n:
        return None
    return n.group(1).strip().strip("\"'")


def discover(root):
    """({nome: (percorso relativo, locale)}, avvisi, errori)."""
    found, warnings, errors = {}, [], []
    for base, local in SOURCES:
        d = root / base
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir()):
            if not p.is_dir() or p.name.startswith("."):
                continue
            rel = f"{base}/{p.name}"
            skill_md = p / "SKILL.md"
            if not skill_md.is_file():
                errors.append(f"{rel}: manca SKILL.md leggibile")
                continue
            try:
                skill_md.read_bytes()
            except OSError:
                errors.append(f"{rel}: SKILL.md non leggibile")
                continue
            name = frontmatter_name(skill_md)
            if name is not None and name != p.name:
                errors.append(f"{rel}: `name` del frontmatter (`{name}`) diverso dalla cartella, "
                              "skill non collegata")
                continue
            if p.name in found:
                warnings.append(f"`{p.name}` esiste in {found[p.name][0]} e in {rel}: vince la locale")
            found[p.name] = (rel, local)
    return found, warnings, errors


def link_target(rel):
    """Destinazione relativa del link `.claude/skills/<n>` verso `rel`."""
    return posixpath.join("..", "..", rel)


def owned_kind(entry):
    """'link' | 'copy' | None: la voce di .claude/skills è dell'helper?"""
    if entry.is_symlink():
        t = os.readlink(entry).replace("\\", "/")
        norm = posixpath.normpath(t)
        if norm.startswith(("../../os/skills/", "../../os/local/skills/")):
            return "link"
        return None
    if entry.is_dir() and (entry / MARKER).is_file():
        return "copy"
    return None


def tree_files(d):
    out = {}
    for dp, dirs, files in os.walk(d):
        dirs.sort()
        for f in files:
            if f == MARKER:
                continue
            p = Path(dp, f)
            out[p.relative_to(d).as_posix()] = p.read_bytes()
    return out


def remove_entry(entry):
    if entry.is_symlink() or entry.is_file():
        entry.unlink()
    else:
        shutil.rmtree(entry)


def make_copy(src, dest, rel):
    shutil.copytree(src, dest)
    (dest / MARKER).write_text(rel + "\n", encoding="utf-8", newline="\n")


def run(root, copy_mode, check, quiet):
    root = Path(root).resolve()
    skills_dir = root / ".claude" / "skills"
    found, warnings, errors = discover(root)
    use_copy = copy_mode or os.name == "nt"
    actions = []  # (verbo, nome) con verbo in nuovo | aggiornato | rimosso
    created = updated = removed = 0
    if not check:
        skills_dir.mkdir(parents=True, exist_ok=True)

    existing = {}
    if skills_dir.is_dir():
        existing = {e.name: e for e in sorted(skills_dir.iterdir())}

    for name, (rel, _local) in sorted(found.items()):
        src = root / rel
        dest = skills_dir / name
        entry = existing.get(name)
        want = link_target(rel)
        if entry is not None or os.path.lexists(dest):
            kind = owned_kind(dest)
            if kind is None:
                warnings.append(f".claude/skills/{name}: voce non gestita da questo helper, "
                                "lasciata dov'è")
                continue
            if kind == "link" and not use_copy:
                if os.readlink(dest).replace("\\", "/") == want and dest.exists():
                    continue
            elif kind == "copy" and use_copy:
                same = tree_files(src) == tree_files(dest) and \
                    (dest / MARKER).read_text(encoding="utf-8").strip() == rel
                if same:
                    continue
            actions.append(("aggiornato", name))
            updated += 1
            if not check:
                remove_entry(dest)
        else:
            actions.append(("nuovo", name))
            created += 1
        if check:
            continue
        if not use_copy:
            try:
                os.symlink(want, dest, target_is_directory=True)
                continue
            except (OSError, NotImplementedError):
                pass
        make_copy(src, dest, rel)

    for name, entry in sorted(existing.items()):
        if name in found:
            continue
        if owned_kind(entry) is None:
            continue  # voce non sua (anche un link rotto): non si tocca
        actions.append(("rimosso", name))
        removed += 1
        if not check:
            remove_entry(entry)

    changed = bool(actions)
    if check:
        for verb, name in actions:
            print(f"farebbe: {verb} .claude/skills/{name}")
        for w in warnings:
            print(f"! avviso: {w}")
        for e in errors:
            print(f"✗ {e}", file=sys.stderr)
        if errors:
            return 1
        if not quiet:
            print(f"✓ {len(found)} skill collegabili")
        return 0
    if quiet and not changed:
        return 0
    print(f"link-skills: {len(found)} skill in .claude/skills/ "
          f"({created} nuove, {updated} aggiornate, {removed} rimosse)")
    for w in warnings:
        print(f"! avviso: {w}")
    for e in errors:
        print(f"! avviso: {e}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="link-skills.py", allow_abbrev=False,
                                 description="Collega le skill in .claude/skills/ per Claude Code.")
    ap.add_argument("--root", default=".", help="radice dell'istanza (default: cartella corrente)")
    ap.add_argument("--copy", action="store_true", help="copia invece di creare link")
    ap.add_argument("--check", action="store_true", help="non scrive; exit 1 se una skill non è valida")
    ap.add_argument("--quiet", action="store_true", help="nessun output se non cambia nulla")
    args = ap.parse_args(argv)
    return run(args.root, args.copy, args.check, args.quiet)


if __name__ == "__main__":
    sys.exit(main())
