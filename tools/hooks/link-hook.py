#!/usr/bin/env python3
"""Collega il gancio supervisore in .claude/settings.json dell'istanza.

Uso: python3 tools/hooks/link-hook.py [--root <cartella>]

Crea o fonde `.claude/settings.json` con il gancio UserPromptSubmit del core.
Idempotente: il gancio già presente (riconosciuto dal comando) non viene duplicato;
ogni altra chiave e ogni altro gancio restano. Solo stdlib.
"""
import argparse
import json
import os
import sys
import tempfile

COMMAND = '"$CLAUDE_PROJECT_DIR"/tools/hooks/supervisor.sh'


def has_hook(entries):
    for entry in entries:
        for h in (entry.get("hooks") or []) if isinstance(entry, dict) else []:
            if isinstance(h, dict) and h.get("command") == COMMAND:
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
    entries = hooks.setdefault("UserPromptSubmit", []) if isinstance(hooks, dict) else None
    if not isinstance(entries, list):
        print(f"✗ {path}: la sezione hooks ha una forma inattesa: niente scritto", file=sys.stderr)
        return 1
    if has_hook(entries):
        print("✓ gancio già collegato, niente da fare")
        return 0
    entries.append({"hooks": [{"type": "command", "command": COMMAND}]})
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
    print(f"✓ gancio collegato in {os.path.relpath(path, root)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".", help="radice dell'istanza (default: cartella corrente)")
    return link(os.path.abspath(ap.parse_args(argv).root))


if __name__ == "__main__":
    sys.exit(main())
