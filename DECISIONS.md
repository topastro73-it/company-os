# Decisions — company-os

> Append-only ADR-lite log. Each entry: what we decided, why, and what we rejected.
> Add entries with `ac decision add "<title>" --why "…" --rejected "…"` or
> `/astro-decision`. Agents read this so past decisions are respected, not relitigated.

## ADR-001 — Un solo master per file: sistema in git verso Drive (osctl publish), operativo da Drive verso git (osctl snapshot)
_2026-12-04 · at ad96dd0_

**Why:** Evita conflitti two-way sullo stesso file; regola 5 del kernel e os/protocols/sync.md

## ADR-002 — Runtime = Claude Code che legge i file; codice solo Python 3 stdlib (piu client Google per Drive) e bash, nessun server
_2026-12-04 · at ad96dd0_

**Why:** Il template deve girare su qualsiasi macchina senza installazioni; il codice serve solo a sincronizzare e controllare

