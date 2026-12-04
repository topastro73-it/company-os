# /finance burn-analysis — Burn rate e runway

## Scopo
Rispondere a "quanto runway abbiamo?": burn lordo e netto, mesi di cassa, tre scenari e il momento in
cui serve il prossimo passo di finanziamento.

## Input
Nessuno; opzionale: orizzonte (default 12 mesi).

## Passi
1. **Carica i dati** da `vault/finance/` (`cashflow.md`, `costi-ricorrenti.md`, `fatturazione.md`) e
   i ricavi ricorrenti dal registro. Fonte e data di ogni numero in testa al report.
2. **Calcola**: burn lordo (uscite mensili), burn netto (uscite meno incassi), cassa disponibile,
   runway in mesi. I prestiti non sono ricavi: restano finanziamenti.
3. **Tre scenari** con le assunzioni scritte: traiettoria attuale, ottimistico, pessimistico (crescita
   più bassa, incassi in ritardo, churn più alto). Il pessimistico è obbligatorio.
4. **Quando serve agire**: mese in cui la cassa scende sotto la soglia critica nei tre scenari, e le
   2-3 leve disponibili (costi, incassi, finanziamento). Quanto e a quali condizioni si raccoglie è una
   proposta per il CEO.

## Formato output
```markdown
---
zone: finance
tier: 🔴
type: burn-analysis
---
# Burn e runway — {YYYY-MM-DD}
Cassa: … · Burn lordo: … · Burn netto: … · Runway: {n} mesi (base) / {n} (pessimistico)
## Scenari   | Scenario | Assunzioni | Burn | Runway |
## Quando serve agire e leve
## Fonti e assunzioni
```

## In cosa differisce
`/finance cashflow` proietta la cassa settimana per settimana a 3 mesi; qui si misura il consumo di
cassa e la durata. Il piano di finanziamento è di `/finance data-room` e `/finance investor-update`.

## Destinazione
Zona `finance` (🔴) → `vault/finance/reports/burn-analysis-{YYYY-MM-DD}.md`. Mai cifre in commit o chat non admin.
Commit (admin): `[finance] analysis: burn e runway {YYYY-MM-DD}`.

## Handoff
Runway <9 mesi → `ceo` (alert immediato) · scenari di assunzioni o prezzo → `/finance scenario-analysis`.
