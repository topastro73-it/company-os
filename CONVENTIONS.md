# Conventions — company-os

> The rules new code MUST follow. Keep this short and current — every planning and
> execution agent reads it before touching code. Vague canon = inconsistent code.

## Stack

- Language / runtime: Markdown (kernel, agenti, skill, protocolli), YAML (config e org), Python 3
  (`tools/osctl/`, `scripts/audit/`), bash (`scripts/audit/secret-scan.sh`, `scripts/hooks/`,
  `scripts/integrations/`).
- Frameworks / key libraries: solo stdlib Python, più `google-api-python-client` per Drive in
  `osctl`. Nessun `requirements.txt`, nessun package manager.
- Why this stack (one line): il runtime è Claude Code che legge file; il codice serve solo a
  sincronizzare e a controllare.

## Naming

- Files / modules: cartelle in kebab-case (`os/skills/opportunity-management/`); agente in
  `os/agents/<slug>/AGENT.md` + `commands/<comando>.md`; skill in `os/skills/<slug>/SKILL.md` +
  `commands/`; regole di zona in `zones/<zona>/CLAUDE.md`.
- Lingua: ogni `.md` di sistema ha il file base in italiano e il gemello `<nome>.en.md` in inglese;
  per i README il base è inglese (`README.md`) e c'è `README.it.md`.
- Config: nel repo solo `config/*.example.yaml`; i file reali sono gitignorati.
- Functions / variables: Python snake_case; messaggi della CLI in italiano.
- Tests: `scripts/audit/tests/test_<modulo>.py` (unittest), fixture in `scripts/audit/fixtures/`.

## Patterns

- Error handling: le CLI escono con codice ≠ 0 quando un guardrail fallisce; le operazioni che
  scrivono fuori (Drive) sono dry-run di default e chiedono `--apply`.
- State / data flow: un solo master per file. Sistema: git → Drive (`osctl publish`). Operativo:
  Drive → git (`osctl snapshot`, scrive `company/.snapshot-manifest.json`). Template pubblico:
  istanza → company-os con `osctl export-template` (sanitizzato, dry-run di default).
- Async / concurrency: nessuna.
- Config & secrets: segreti solo in `.env` (mai versionato, c'è `.env.example`); dati 🔴 solo in
  `vault/` o in percorsi gitignorati; `secret-scan.sh` blocca il resto.

## Testing

- Framework: `unittest` (stdlib) più gli script di `scripts/audit/`.
- What must be tested: ogni guardrail nuovo o modificato ha il suo selftest in
  `scripts/audit/tests/`, eseguito da CI.
- CI bloccante (`.github/workflows/audit.yml`): secret-scan, link-lint `--strict`, ledger-check,
  unittest, convention-check `--strict`, i18n-parity `--strict`. Informativi: frontmatter-check,
  system-health.
- Style: test su codice reale, niente test che fanno grep sul sorgente.

## Changelog e versioni

- Ogni modifica a `os/`, `zones/`, `config/`, `CLAUDE.md`, `tools/` aggiunge una voce in cima a
  `system/CHANGELOG.md` e `system/CHANGELOG.en.md` nello stesso commit
  (`os/protocols/changelog.md`).
- Formato: `## [X.Y.Z] — <categoria>: <sintesi>` e righe `- <categoria>(<area>): <testo>`.
  Categorie: `feat` (MINOR), `change` / `fix` / `refactor` (PATCH), `breaking` (MAJOR).
- Commit in inglese: `<categoria>: <sintesi> (X.Y.Z)`.

## File layout

- Where new code goes: CLI e librerie in `tools/osctl/` (`lib/`); guardrail in `scripts/audit/`;
  agenti in `os/agents/`, skill in `os/skills/`, protocolli in `os/protocols/`.
- Mai dati reali nel template: niente nomi di aziende, clienti o persone reali, niente percorsi
  personali.

## Voice

A report to a human **leads with the change or the decision** and keeps the evidence short
and beneath it. Two kinds of output exist: things that change what the reader does (a
decision, a bug found, a count that matters), and evidence that work happened (everything
else). Lead with the first kind; cut the second, or say in one line where the full version
lives instead of pasting it.

Every reporting slot — a command's summary, a status line, a completion message — states
either **how much it may emit** ("in one line, naming the count") or **when it emits
nothing** ("say nothing when there is nothing to report"). A slot with no stated bound tends
toward more, because omitting something feels risky and including something extra feels
free — so state the bound explicitly rather than trusting judgment in the moment.

This rule governs human-facing messages only. `PLAN.md`, `CRITERIA.md`, and a verifier's
structured return and log stay as dense as they need to be — thinning a machine-read artifact
to satisfy this rule would remove the detail another automated step depends on.

Free-form narration — the prose written between actions, not from a declared reporting slot
— should follow the same instinct: lead with the change, keep evidence short. This half is
convention, not enforcement — nothing checks it.
