#!/usr/bin/env bash
# Gancio UserPromptSubmit: ricorda a ogni messaggio supervisore, skill e riga finale.
# Ricorda, non obbliga: esce sempre 0, non blocca, non usa la rete, non scrive su stderr.
# Config opzionale: config/company.yaml (assistant.supervisor, language). Senza: default.
trap 'exit 0' EXIT
exec 2>/dev/null
cat >/dev/null 2>&1 || true

R="${CLAUDE_PROJECT_DIR:-$(pwd)}"
F="$R/config/company.yaml"
SUP=ceo
LANG_CODE=it

if [ -r "$F" ] && command -v python3 >/dev/null 2>&1; then
  OUT="$(python3 -c '
import re, sys
# niente cwd in sys.path (una yaml.py nel progetto non deve essere caricata); il user-site resta
sys.path[:] = [p for p in sys.path if p not in ("", ".")]
try:
    text = open(sys.argv[1], encoding="utf-8").read()
except Exception:
    sys.exit(0)

def strip_comment(v):
    q = ""
    for i, c in enumerate(v):
        if q:
            if c == q:
                q = ""
        elif c in "\"\x27":
            q = c
        elif c == "#" and (i == 0 or v[i - 1] in " \t"):
            return v[:i]
    return v

def value(lines, i, rest):
    v = strip_comment(rest).strip()
    if re.match(r"^[>|][-+0-9]*$", v):
        for nxt in lines[i + 1:]:
            t = strip_comment(nxt).strip()
            if t:
                return t if nxt[:1] in " \t" else ""
        return ""
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"\x27":
        v = v[1:-1]
    return v

def fallback(text):
    lines = text.splitlines()
    sup = lang = ""
    in_sec = False
    for i, ln in enumerate(lines):
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if ln[0] not in " \t":
            in_sec = False
            m = re.match(r"^language:(.*)$", ln)
            if m:
                lang = value(lines, i, m.group(1))
            m = re.match(r"^assistant:(.*)$", ln)
            if m:
                in_sec = True
                inl = re.search(r"supervisor:[ \t]*[\"\x27]?([A-Za-z0-9-]+)", strip_comment(m.group(1)))
                if inl:
                    sup = inl.group(1)
        elif in_sec:
            m = re.match(r"^[ \t]+supervisor:(.*)$", ln)
            if m:
                sup = value(lines, i, m.group(1))
    return sup, lang

sup = lang = ""
try:
    import yaml
    d = yaml.safe_load(text)
    if isinstance(d, dict):
        a = d.get("assistant")
        if isinstance(a, dict):
            sup = str(a.get("supervisor") or "").strip()
        lang = str(d.get("language") or "").strip()
except Exception:
    try:
        sup, lang = fallback(text)
    except Exception:
        sup = lang = ""
print(sup)
print(lang)
' "$F" 2>/dev/null || true)"
  S="$(printf '%s\n' "$OUT" | sed -n 1p)"
  L="$(printf '%s\n' "$OUT" | sed -n 2p)"
  case "$S" in
    ""|*[!a-z0-9-]*) ;;
    *) SUP="$S" ;;
  esac
  case "$L" in
    en|EN|en-*|EN-*) LANG_CODE=en ;;
  esac
fi

if [ "$LANG_CODE" = en ]; then
  cat <<MSG
Reminder: every message goes to the supervisor "$SUP" (no exceptions, even a one-line question). Load the skill ricerca-contesto before answering. Use subagents only when two or more competences are needed. Closing line: Agents is never "none" and Skills is always filled in.
MSG
else
  cat <<MSG
Promemoria: ogni messaggio è preso dal supervisore "$SUP" (nessuna eccezione, anche una domanda di una riga). Carica la skill ricerca-contesto prima di rispondere. Subagenti solo se servono due o più competenze. Riga finale: Agents mai "none" e Skills sempre compilato.
MSG
fi
exit 0
