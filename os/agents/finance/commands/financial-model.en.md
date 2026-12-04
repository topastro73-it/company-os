# /finance financial-model — Financial model

## Purpose
Build the 12-24 month model (P&L and cash) with explicit assumptions and sensitivity analysis, also
as a spreadsheet with readable formulas.

## Input
- Horizon (12 or 24 months). Optional: spreadsheet format.

## Steps
1. **Load the current metrics** from `vault/finance/` and the priorities from the OKRs in
   `direzione`.
2. **Write the assumptions**: growth, churn, average value per customer, costs, hiring plan. Every
   assumption has a source or is marked "hypothesis".
3. **Build** revenue, cost of sales, gross margin, operating costs by category, operating margin,
   cash flow. Loans and financing sit under cash, never in revenue.
4. **Summary unit economics** (see `/finance unit-economics` for the detail).
5. **Sensitivity** on the 3-4 variables that move the result the most.
6. If the spreadsheet is requested, use the `spreadsheet-generation` skill: transparent formulas,
   assumptions on a separate sheet.

## Output format
```markdown
---
zone: finance
tier: 🔴
type: financial-model
---
# Financial model — {horizon} — {YYYY-MM-DD}
## Assumptions   ## P&L   ## Cash
## Unit economics (summary)   ## Sensitivity
```

## How it differs
`/finance cashflow` projects cash only, over 3 months; `/finance scenario-analysis` tests one
variable; here the full model is built, whose data the others use.

## Destination
`finance` zone (🔴) → `vault/finance/financial-model.md` (and, if requested, `financial-model-{YYYY-MM-DD}.xlsx`).
Commit (admin): `[finance] model: financial model {YYYY-MM-DD}`.

## Handoff
Hiring or spending assumptions → `ceo` · tax advice on items → "to be validated with the accountant".
