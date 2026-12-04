# /finance budget-review — Budget contro consuntivo

## Scopo
Confrontare il budget con il consuntivo del periodo, trovare gli scostamenti che contano e proporre
aggiustamenti.

## Input
- Periodo (obbligatorio). Il budget è un file di zona; se non esiste, il comando si ferma e lo dice.

## Passi
1. **Carica** il budget del periodo e il consuntivo da `vault/finance/` (registri di fatturazione,
   costi ricorrenti, cashflow). Se manca uno dei due, fermati: nessun numero inventato.
2. **Scostamenti**: voci sopra budget, voci sotto budget, scostamenti significativi (soglia scritta
   nel report) con la causa se nota.
3. **Proiezione di fine periodo** sul trend attuale, con l'assunzione dichiarata.
4. **Aggiustamenti proposti**: tagli, rinvii, riallocazioni; ogni spesa rilevante è una decisione del
   CEO.

## Formato output
```markdown
---
zone: finance
tier: 🔴
type: budget-review
---
# Budget review — {periodo}
## Sintesi   ## Scostamenti | Voce | Budget | Consuntivo | Scostamento | Causa |
## Proiezione di fine periodo   ## Aggiustamenti proposti
```

## In cosa differisce
`/finance cashflow` guarda la cassa futura; `/finance scadenzario` le scadenze; qui si misura la
spesa contro il piano.

## Destinazione
Zona `finance` (🔴) → `vault/finance/reports/budget-review-{periodo}.md`.
Commit (admin): `[finance] budget: review {periodo}`.

## Handoff
Spesa rilevante o taglio → `ceo` · costi di un fornitore → `compliance` se serve un vendor assessment.
