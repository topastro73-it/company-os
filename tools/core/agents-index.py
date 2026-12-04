#!/usr/bin/env python3
"""Genera l'indice degli agenti (`os/agents/AGENTS.md` e `AGENTS.en.md`) dagli `AGENT.md`.

Legge `os/agents/<slug>/AGENT.md` (+ `AGENT.en.md`) e `os/local/agents/<slug>/AGENT.md`. Un agente è
marcato locale se sta in `os/local/agents/` o se, esistendo `tools/core/MANIFEST`, il suo `AGENT.md`
non vi è elencato; a parità di slug vince quello locale. Per ogni agente: slug (cartella), nome (titolo
H1), missione (prima frase del primo paragrafo dopo il primo `## `, al massimo 200 caratteri), skill di
base (dalla riga di base, "—" se manca) e comandi (`commands/*.md`, esclusi i `.en.md`). Il `.md`
usa i dati di `AGENT.md`, il `.en.md` quelli di `AGENT.en.md` (un agente locale senza `.en.md` usa i
dati italiani ed è marcato). Un `AGENT.md` illeggibile o senza titolo non fa fallire il generatore:
la riga ha "—". L'output è deterministico. Gli indici sono dell'istanza (fuori dal MANIFEST): ogni
istanza rigenera il proprio.

Uso:
    python3 tools/core/agents-index.py [--root DIR] [--check]

    --check   non scrive: exit 1 se un indice differisce dal generato (nomina il file)
"""
import argparse
import re
import sys
from pathlib import Path

OUT_IT = "os/agents/AGENTS.md"
OUT_EN = "os/agents/AGENTS.en.md"
MANIFEST_REL = "tools/core/MANIFEST"
COMMAND = "python3 tools/core/agents-index.py"
MISSION_MAX = 200
DASH = "—"
BASE_PREFIX = {"it": "**Skill di base:**", "en": "**Base skills:**"}

HOW_IT = """## Come si invoca un agente

1. **Leggi** `os/agents/{slug}/AGENT.md` e diventa quel ruolo.
2. **Carica** `zones/_root/context/` una volta per sessione (non a ogni step).
3. **Leggi** il comando in `os/agents/{slug}/commands/{cmd}.md` (`/{slug} {cmd} [arg]`).
4. **Carica i dati della zona** pertinente: in sessione admin = `company/{zona}/` e `vault/`;
   per i collaboratori = la cartella Drive della zona.
5. **Esegui e salva nella zona corretta** (le output rules di ogni comando parlano per
   zona, mai per path assoluto). Frontmatter minimo su ogni output: `zone:`, `tier:`,
   `type:` (+ `render: gdoc` per i deliverable umani).
6. **Scritture esterne** (ClickUp, HubSpot, email, publish/share Drive): SEMPRE
   PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`).
7. **Persisti**: in admin, commit `[slug] azione: descrizione`; su Drive scrive il
   collaboratore, lo snapshot nightly committa per lui.
8. **Handoff**: indica sempre agente e comando successivo quando il lavoro continua altrove.

MCP assente → graceful degradation: segnala e prosegui con i file di zona. Mai bloccare.

La mappa degli handoff tra agenti è in `os/protocols/agent-handoffs.md`."""

HOW_EN = """## How to invoke an agent

1. **Read** `os/agents/{slug}/AGENT.en.md` (or `AGENT.md`) and become that role.
2. **Load** `zones/_root/context/` once per session (not at every step).
3. **Read** the command in `os/agents/{slug}/commands/{cmd}.md` (`/{slug} {cmd} [arg]`).
4. **Load the relevant zone data**: in an admin session = `company/{zone}/` and `vault/`;
   for collaborators = the zone's Drive folder.
5. **Run and save in the right zone** (every command's output rules speak by zone, never
   by absolute path). Minimum frontmatter on every output: `zone:`, `tier:`, `type:`
   (+ `render: gdoc` for human deliverables).
6. **External writes** (ClickUp, HubSpot, email, Drive publish/share): ALWAYS
   PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`).
7. **Persist**: in admin, commit `[slug] action: description`; on Drive the collaborator
   writes, the nightly snapshot commits for them.
8. **Handoff**: always name the next agent and command when the work continues elsewhere.

MCP missing → graceful degradation: say so and carry on with the zone files. Never block.

The handoff map between agents is in `os/protocols/agent-handoffs.md`."""


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


ABBREVIATIONS = ("es.", "e.g.", "i.e.", "ecc.", "etc.")


def first_sentence(text):
    """Prima frase: si ferma a . ! ? seguito da spazio, ma non dopo un'abbreviazione."""
    for m in re.finditer(r"(?<=[.!?])\s", text):
        words = text[:m.start()].split()
        last = words[-1].lstrip("(\"'[").lower() if words else ""
        if last not in ABBREVIATIONS:
            return text[:m.start()]
    return text


def parse_agent(text, lang):
    """{name, mission, base} da un AGENT.md; chiavi None se mancano (None = illeggibile)."""
    out = {"name": None, "mission": None, "base": None}
    if text is None:
        return out
    lines = text.splitlines()
    h1 = next((i for i, ln in enumerate(lines) if re.match(r"^# \S", ln)), None)
    if h1 is None:
        return out
    out["name"] = lines[h1][2:].strip()
    for ln in lines[h1 + 1:]:
        if not ln.strip():
            continue
        if ln.startswith(BASE_PREFIX[lang]):
            out["base"] = ln[len(BASE_PREFIX[lang]):].strip() or None
        break
    h2 = next((i for i, ln in enumerate(lines) if ln.startswith("## ")), None)
    if h2 is not None:
        para = []
        for ln in lines[h2 + 1:]:
            if not ln.strip():
                if para:
                    break
                continue
            if ln.startswith("#"):
                break
            para.append(ln.strip())
        if para:
            first = first_sentence(" ".join(para))
            if len(first) > MISSION_MAX:
                first = first[:MISSION_MAX - 1].rstrip() + "…"
            out["mission"] = first
    return out


def manifest_entries(root):
    text = read(Path(root) / MANIFEST_REL)
    if text is None:
        return None
    return {ln.split(None, 1)[1].strip() for ln in text.splitlines()
            if ln.strip() and not ln.startswith("#") and len(ln.split(None, 1)) == 2}


def collect(root):
    """{slug: dict} per gli agenti di core e locali (il locale vince a parità di slug)."""
    root = Path(root)
    entries = manifest_entries(root)
    agents = {}
    for base, local_dir in (("os/agents", False), ("os/local/agents", True)):
        d = root / base
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir()):
            md = p / "AGENT.md"
            if not (p.is_dir() and md.is_file()):
                continue
            rel = f"{base}/{p.name}/AGENT.md"
            local = local_dir or (entries is not None and rel not in entries)
            cmds = sorted(c.stem for c in (p / "commands").glob("*.md")
                          if not c.name.endswith(".en.md")) if (p / "commands").is_dir() else []
            en_text = read(p / "AGENT.en.md") if (p / "AGENT.en.md").is_file() else None
            agents[p.name] = {
                "slug": p.name, "local": local, "commands": cmds,
                "it": parse_agent(read(md), "it"),
                "en": parse_agent(en_text, "en") if en_text is not None else None,
            }
    return agents


def cell(text):
    return (text or DASH).replace("|", "\\|")


def render(agents, lang):
    en = lang == "en"
    out = ["# Agents index" if en else "# Indice degli agenti", "",
           f"<!-- Generated by `{COMMAND}`: do not edit by hand. -->" if en else
           f"<!-- Generato da `{COMMAND}`: non editare a mano. -->", "",
           (f"Generated from each agent's `AGENT.en.md`. Regenerate with `{COMMAND}`; local agents "
            "(`os/local/agents/` or not in `tools/core/MANIFEST`) are marked (local).") if en else
           (f"Generato dall'`AGENT.md` di ogni agente. Si rigenera con `{COMMAND}`; gli agenti "
            "locali (`os/local/agents/` o fuori da `tools/core/MANIFEST`) sono marcati (locale)."), "",
           "| Agent | Slug | Mission | Base skills | Commands |" if en else
           "| Agente | Slug | Missione | Skill di base | Comandi |",
           "|---|---|---|---|---|"]
    for slug in sorted(agents):
        a = agents[slug]
        data, fallback = a["en"], False
        if not en or data is None:
            data = a["it"]
            fallback = en
        name = cell(data["name"])
        if a["local"]:
            name += " (local)" if en else " (locale)"
        if fallback:
            name += " (IT only)"
        cmds = " · ".join(f"`{c}`" for c in a["commands"]) or DASH
        out.append(f"| {name} | `{slug}` | {cell(data['mission'])} | {cell(data['base'])} | {cmds} |")
    out += ["", HOW_EN if en else HOW_IT]
    return "\n".join(out).rstrip("\n") + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="agents-index.py", allow_abbrev=False,
                                 description="Genera os/agents/AGENTS.md e AGENTS.en.md dagli AGENT.md.")
    ap.add_argument("--root", default=".", help="radice dell'istanza (default: cartella corrente)")
    ap.add_argument("--check", action="store_true", help="non scrive: exit 1 se gli indici differiscono")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    agents = collect(root)
    targets = ((OUT_IT, render(agents, "it")), (OUT_EN, render(agents, "en")))
    if args.check:
        stale = [rel for rel, text in targets if read(root / rel) != text]
        if stale:
            for rel in stale:
                print(f"✗ {rel} non è aggiornato: lancia `{COMMAND}`", file=sys.stderr)
            return 1
        print(f"✓ indici degli agenti aggiornati ({len(agents)} agenti)")
        return 0
    for rel, text in targets:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    print(f"✓ indici scritti: {len(agents)} agenti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
