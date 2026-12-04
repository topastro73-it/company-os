# /finance budget-review — Budget versus actuals

## Purpose
Compare the budget with the period's actuals, find the variances that matter and propose adjustments.

## Input
- Period (required). The budget is a zone file; if it does not exist, the command stops and says so.

## Steps
1. **Load** the period's budget and actuals from `vault/finance/` (invoicing registers, recurring
   costs, cashflow). If either is missing, stop: no invented numbers.
2. **Variances**: items over budget, items under budget, significant variances (threshold written in
   the report) with the cause if known.
3. **End-of-period projection** on the current trend, with the assumption declared.
4. **Proposed adjustments**: cuts, deferrals, reallocations; every material spend is a CEO decision.

## Output format
```markdown
---
zone: finance
tier: 🔴
type: budget-review
---
# Budget review — {period}
## Summary   ## Variances | Item | Budget | Actual | Variance | Cause |
## End-of-period projection   ## Proposed adjustments
```

## How it differs
`/finance cashflow` looks at future cash; `/finance scadenzario` at deadlines; here spending is
measured against the plan.

## Destination
`finance` zone (🔴) → `vault/finance/reports/budget-review-{period}.md`.
Commit (admin): `[finance] budget: review {period}`.

## Handoff
Material spend or cut → `ceo` · supplier costs → `compliance` if a vendor assessment is needed.
