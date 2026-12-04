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
  OUT="$(python3 -I -c '
import re, sys
try:
    text = open(sys.argv[1], encoding="utf-8").read()
except Exception:
    sys.exit(0)
sup = lang = ""
try:
    import yaml
    d = yaml.safe_load(text)
    if isinstance(d, dict):
        a = d.get("assistant")
        if isinstance(a, dict):
            sup = str(a.get("supervisor") or "")
        lang = str(d.get("language") or "")
except Exception:
    sup = lang = ""
    m = re.search(r"^language:[ \t]*[\"\x27]?([A-Za-z-]+)", text, re.M)
    if m:
        lang = m.group(1)
    sec = re.search(r"^assistant:[ \t]*(.*(?:\n(?:[ \t].*|))*)", text, re.M)
    if sec:
        m = re.search(r"supervisor:[ \t]*[\"\x27]?([A-Za-z0-9-]+)", sec.group(1))
        if m:
            sup = m.group(1)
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
