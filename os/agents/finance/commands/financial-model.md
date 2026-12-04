# /finance financial-model — Modello finanziario

## Scopo
Costruire il modello a 12-24 mesi (conto economico e cassa) con assunzioni esplicite e analisi di
sensibilità, anche come foglio di calcolo con formule leggibili.

## Input
- Orizzonte (12 o 24 mesi). Opzionale: formato foglio di calcolo.

## Passi
1. **Carica le metriche correnti** da `vault/finance/` e le priorità dagli OKR in `direzione`.
2. **Scrivi le assunzioni**: crescita, churn, valore medio per cliente, costi, piano di assunzioni.
   Ogni assunzione ha una fonte o è marcata "ipotesi".
3. **Costruisci** ricavi, costo del venduto, margine lordo, costi operativi per categoria, margine
   operativo, flusso di cassa. Prestiti e finanziamenti stanno sotto la cassa, mai nei ricavi.
4. **Unit economics** di sintesi (rinvio a `/finance unit-economics` per il dettaglio).
5. **Sensibilità** sulle 3-4 variabili che muovono di più il risultato.
6. Se richiesto il foglio di calcolo, usa la skill `spreadsheet-generation`: formule trasparenti,
   assunzioni in un foglio a parte.

## Formato output
```markdown
---
zone: finance
tier: 🔴
type: financial-model
---
# Modello finanziario — {orizzonte} — {YYYY-MM-DD}
## Assunzioni   ## Conto economico   ## Cassa
## Unit economics (sintesi)   ## Sensibilità
```

## In cosa differisce
`/finance cashflow` proietta la sola cassa a 3 mesi; `/finance scenario-analysis` testa una variabile;
qui si costruisce il modello completo di cui gli altri usano i dati.

## Destinazione
Zona `finance` (🔴) → `vault/finance/financial-model.md` (e, se richiesto, `financial-model-{YYYY-MM-DD}.xlsx`).
Commit (admin): `[finance] model: modello finanziario {YYYY-MM-DD}`.

## Handoff
Assunzioni di assunzione o spesa → `ceo` · consulenza fiscale sulle voci → "da validare col commercialista".
