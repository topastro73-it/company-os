#!/usr/bin/env python3
"""Collega i ganci del core in .claude/settings.json dell'istanza.

Uso: python3 tools/hooks/link-hook.py [--root <cartella>]

Crea o fonde `.claude/settings.json` con due ganci del core: `UserPromptSubmit` (promemoria del
supervisore, `tools/hooks/supervisor.sh`) e `SessionStart` (`tools/hooks/link-skills.py`, che collega le
skill in `.claude/skills/`). Idempotente: un gancio già presente (riconosciuto dal comando) non viene
duplicato; ogni altra chiave e ogni altro gancio restano. Solo stdlib.
"""
import argparse
import json
import os
import sys
import tempfile

COMMAND = '"$CLAUDE_PROJECT_DIR"/tools/hooks/supervisor.sh'
SESSION_COMMAND = ('python3 "$CLAUDE_PROJECT_DIR"/tools/hooks/link-skills.py '
                   '--root "$CLAUDE_PROJECT_DIR" --quiet')
HOOKS = (("UserPromptSubmit", COMMAND), ("SessionStart", SESSION_COMMAND))


def has_hook(entries, command=COMMAND):
    for entry in entries:
        for h in (entry.get("hooks") or []) if isinstance(entry, dict) else []:
            if isinstance(h, dict) and h.get("command") == command:
                return True
    return False


def link(root):
    path = os.path.join(root, ".claude", "settings.json")
    data = {}
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            print(f"✗ {path} non è un JSON valido ({e}): niente scritto", file=sys.stderr)
            return 1
        if not isinstance(data, dict):
            print(f"✗ {path} non è un oggetto JSON: niente scritto", file=sys.stderr)
            return 1
    hooks = data.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        print(f"✗ {path}: la sezione hooks ha una forma inattesa: niente scritto", file=sys.stderr)
        return 1
    added = []
    for event, command in HOOKS:
        entries = hooks.setdefault(event, [])
        if not isinstance(entries, list):
            print(f"✗ {path}: la sezione hooks ha una forma inattesa: niente scritto", file=sys.stderr)
            return 1
        if not has_hook(entries, command):
            entries.append({"hooks": [{"type": "command", "command": command}]})
            added.append(event)
    if not added:
        print("✓ ganci già collegati, niente da fare")
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print(f"✓ ganci collegati ({', '.join(added)}) in {os.path.relpath(path, root)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".", help="radice dell'istanza (default: cartella corrente)")
    return link(os.path.abspath(ap.parse_args(argv).root))


if __name__ == "__main__":
    sys.exit(main())
