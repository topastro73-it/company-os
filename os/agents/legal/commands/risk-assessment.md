# /legal risk-assessment — Rischi legali

## Scopo
Una vista ordinata dei rischi legali dell'azienda, con le prime azioni da fare.

## Input
Nessuno. Cadenza consigliata: semestrale, o prima di una decisione strategica.

## Passi
1. Analizza i rischi per area: contratti, proprietà intellettuale, privacy e dati, lavoro,
   normativa di settore, societario.
2. Per ogni rischio: descrizione, probabilità (A/M/B), impatto (A/M/B), stato attuale, mitigazione.
3. Ordina per gravità (probabilità per impatto).
4. Proponi le 5 azioni immediate, ognuna con owner e scadenza.
5. Per i rischi sulla conformità a un framework rimanda a `/compliance gap-analysis`, senza rifare l'analisi.

## Formato output
Un file markdown con frontmatter `zone: compliance`, `tier: 🟡`, `type: legal-risk`, poi tabella dei
rischi ordinata per gravità e le 5 azioni. In fondo il disclaimer.

## Destinazione
Zona `compliance` → `legal/legal-risk-{YYYY-MM-DD}.md`.
Commit (admin): `[legal] risk: valutazione dei rischi legali {YYYY-MM-DD}`.

## Handoff
Rischi critici → `ceo` (decisione) · framework e certificazioni → `compliance` · costi → `finance`.
