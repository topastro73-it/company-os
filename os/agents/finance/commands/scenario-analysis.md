# /finance scenario-analysis — Scenario "what if"

## Scopo
Misurare l'effetto di una variabile (crescita, churn, assunzioni, cambio di prezzo, un grande cliente
perso o vinto) su ricavi, costi, runway e redditività.

## Input
- La variabile o la domanda "e se…" (obbligatorio).

## Passi
1. **Definisci la variabile** e il suo intervallo, con le assunzioni scritte.
2. **Modella tre scenari**: base, ottimistico, pessimistico, partendo dai dati di `vault/finance/` e
   dalla pipeline ponderata della zona `commerciale`.
3. **Per ogni scenario**: effetto su ricavi, costi, runway, redditività.
4. **Punti critici**: pareggio, punto di non ritorno, rischi maggiori.
5. **Raccomanda** quale scenario pianificare e quali segnali fanno cambiare piano. Mai un forecast
   come certezza: intervalli e assunzioni.

## Formato output
```markdown
---
zone: finance
tier: 🔴
type: scenario-analysis
---
# Scenario — {tema} — {YYYY-MM-DD}
## Variabile e assunzioni
## Scenari   | Scenario | Ricavi | Costi | Runway | Redditività |
## Punti critici
## Raccomandazione e segnali di cambio piano
```

## In cosa differisce
`/finance burn-analysis` fotografa il consumo attuale; `/finance cashflow` proietta la cassa a 3 mesi
con uno scenario pessimistico fisso; qui si testa una variabile scelta, con tre scenari su misura.

## Destinazione
Zona `finance` (🔴) → `vault/finance/reports/scenario-{slug}.md`.
Commit (admin): `[finance] scenario: {tema}`.

## Handoff
Decisione di spesa o strategica → `ceo` · impatto sul prezzo → `/finance pricing-model`.
