#!/usr/bin/env bash
# Gancio UserPromptSubmit: ricorda a ogni messaggio supervisore, skill e riga finale.
# Ricorda, non obbliga: esce sempre 0, non blocca, non usa la rete, non scrive su stderr.
# Config opzionale: config/company.yaml (assistant.supervisor, assistant.judge, language). Senza: default.
trap 'exit 0' EXIT
exec 2>/dev/null
cat >/dev/null 2>&1 || true

R="${CLAUDE_PROJECT_DIR:-$(pwd)}"
F="$R/config/company.yaml"
SUP=ceo
LANG_CODE=it
JUDGE=ask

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

def judge_raw(rest):
    # off/no/false senza virgolette sono booleani false in YAML 1.1: valgono off
    v = strip_comment(rest).strip()
    if v.lower() in ("false", "no", "n"):
        return "off"
    return value([], 0, rest)

def fallback(text):
    lines = text.splitlines()
    sup = lang = jdg = ""
    in_sec = False
    child = None  # rientro dei figli diretti di assistant: (il primo rientro visto nella sezione)
    for i, ln in enumerate(lines):
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if ln[0] not in " \t":
            in_sec = False
            child = None
            m = re.match(r"^language:(.*)$", ln)
            if m:
                lang = value(lines, i, m.group(1))
            m = re.match(r"^assistant:(.*)$", ln)
            if m:
                in_sec = True
                inl = re.search(r"supervisor:[ \t]*[\"\x27]?([A-Za-z0-9-]+)", strip_comment(m.group(1)))
                if inl:
                    sup = inl.group(1)
                inj = re.search(r"judge:[ \t]*([^,}]*)", strip_comment(m.group(1)))
                if inj:
                    jdg = judge_raw(inj.group(1))
        elif in_sec:
            ind = ln[:len(ln) - len(ln.lstrip(" \t"))]
            if child is None:
                child = ind
            if ind != child:
                continue  # chiavi annidate (es. models.supervisor) non valgono
            m = re.match(r"^[ \t]+supervisor:(.*)$", ln)
            if m:
                sup = value(lines, i, m.group(1))
            m = re.match(r"^[ \t]+judge:(.*)$", ln)
            if m:
                jdg = judge_raw(m.group(1))
    return sup, lang, jdg

sup = lang = jdg = ""
try:
    import yaml
    d = yaml.safe_load(text)
    if isinstance(d, dict):
        a = d.get("assistant")
        if isinstance(a, dict):
            sup = str(a.get("supervisor") or "").strip()
            j = a.get("judge")
            # off senza virgolette è il booleano false: vale off; il resto fuori lista cade su ask
            jdg = "off" if j is False else ("" if j is None else str(j).strip())
        lang = str(d.get("language") or "").strip()
except Exception:
    try:
        sup, lang, jdg = fallback(text)
    except Exception:
        sup = lang = jdg = ""
print(sup)
print(lang)
print(jdg.lower())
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
  J="$(printf '%s\n' "$OUT" | sed -n 3p)"
  case "$J" in
    always|off) JUDGE="$J" ;;
  esac
fi

if [ "$LANG_CODE" = en ]; then
  cat <<MSG
Reminder: every message goes to the supervisor "$SUP" (no exceptions, even a one-line question). Load the skill context-search before answering. Use subagents only when two or more competences are needed. Closing line: Agents is never "none" and Skills is always filled in.
MSG
else
  cat <<MSG
Promemoria: ogni messaggio è preso dal supervisore "$SUP" (nessuna eccezione, anche una domanda di una riga). Carica la skill context-search prima di rispondere. Subagenti solo se servono due o più competenze. Riga finale: Agents mai "none" e Skills sempre compilato.
MSG
fi

# Numeri e fatti di stato (assistant.judge): ask = chiede alla persona, always = passa sempre, off = niente.
if [ "$LANG_CODE" = en ]; then
  case "$JUDGE" in
    ask) echo "Numbers and status facts (revenue, payments received, costs, signed, paid, metrics): ask the person, in one line and without blocking the answer, whether to run them through /judge check before taking them as good." ;;
    always) echo "Numbers and status facts (revenue, payments received, costs, signed, paid, metrics): always run them through /judge check before taking them as good, without asking." ;;
  esac
else
  case "$JUDGE" in
    ask) echo "Numeri e fatti di stato (ricavi, incassi, costi, firmato, pagato, metriche): chiedi alla persona, in una riga e senza bloccare la risposta, se passarli da /judge check prima di darli per buoni." ;;
    always) echo "Numeri e fatti di stato (ricavi, incassi, costi, firmato, pagato, metriche): passali sempre da /judge check prima di darli per buoni, senza chiedere." ;;
  esac
fi
exit 0
