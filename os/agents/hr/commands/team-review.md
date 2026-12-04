# /hr team-review — Analisi del team

## Scopo
Capire se il team ha le persone giuste per gli obiettivi: capacità, gap, rischi, benessere, struttura.

## Input
Nessuno. Cadenza consigliata: trimestrale, o prima di un piano di assunzioni.

## Passi
1. Analizza il team attuale da `team/org-chart.md`: ruoli coperti, gap, capacità, matrice delle competenze.
2. Confronta con roadmap e OKR di `strategy/`: ci sono le persone giuste per gli obiettivi?
3. Individua i rischi: single point of failure, sovraccarico, rischio di abbandono.
4. Proponi assunzioni necessarie, riorganizzazioni, formazione.
5. Citi solo ruoli e aggregati: nessun compenso né giudizio nominativo sulla performance.

## Formato output
```markdown
---
zone: direzione
tier: 🟡
type: team-review
---
# Team review — {YYYY-MM-DD}

## Copertura e gap
## Rischi
## Proposte (max 5, ognuna con owner e scadenza)
```

## Destinazione
Zona `direzione` → `team/reviews/team-review-{YYYY-MM-DD}.md`.
Commit (admin): `[hr] review: analisi del team {YYYY-MM-DD}`.

## Handoff
Assunzioni → `/hr hiring-profile` · budget → `finance` · decisioni di struttura → `ceo`.
