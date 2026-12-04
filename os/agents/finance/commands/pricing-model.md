# /finance pricing-model — Modello economico del prezzo

## Scopo
Misurare l'effetto finanziario di un cambio di prezzo o di packaging: ricavi, margini, conversione,
churn.

## Input
- La modifica ipotizzata (obbligatorio).

## Passi
1. Carica il framework dalla skill `pricing-strategy` e il **listino ufficiale** da
   `vault/finance/pricing.md` (solo sessione admin).
2. **Modella l'impatto** della modifica su ricavi, margine, conversione, churn, valore medio per
   cliente; le assunzioni sono scritte e marcate "ipotesi" se non misurate.
3. **Sensibilità**: a quale prezzo si massimizzano i ricavi, a quale si perdono clienti.
4. **Confronto** con il mercato e i competitor solo con fonte pubblica citata.
5. **Raccomanda** con proiezione a 6-12 mesi e il segnale che farebbe tornare indietro.

## Formato output
```markdown
---
zone: finance
tier: 🔴
type: pricing-model
---
# Modello del prezzo — {modifica} — {YYYY-MM-DD}
## Listino attuale e modifica   ## Assunzioni
## Impatto   | Metrica | Oggi | Dopo | Δ |
## Sensibilità   ## Raccomandazione (6-12 mesi)
```

## In cosa differisce
Il **listino ufficiale** resta di `vault/finance/pricing.md` e della skill `pricing-strategy`: questo
comando non lo cambia, lo analizza. Il preventivo di una trattativa è `/sales pricing-quote`. Non è
`/finance scenario-analysis` (variabile generica) né `/finance unit-economics`.

## Destinazione
Zona `finance` (🔴) → `vault/finance/reports/pricing-model-{YYYY-MM-DD}.md`.
Commit (admin): `[finance] pricing: impatto economico {YYYY-MM-DD}`.

## Handoff
Decisione sul prezzo → `ceo` (`/ceo decision`) · packaging → `product` · riscontro dal campo → `sales`.
