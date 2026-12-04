# /finance burn-analysis — Burn rate and runway

## Purpose
Answer "how much runway do we have?": gross and net burn, months of cash, three scenarios and the
moment when the next funding step is needed.

## Input
None; optional: horizon (default 12 months).

## Steps
1. **Load the data** from `vault/finance/` (`cashflow.md`, `costi-ricorrenti.md`, `fatturazione.md`)
   and recurring revenue from the register. Source and date of every number at the top of the report.
2. **Compute**: gross burn (monthly outflows), net burn (outflows minus inflows), available cash,
   runway in months. Loans are not revenue: they stay financing.
3. **Three scenarios** with the assumptions written down: current trajectory, optimistic, pessimistic
   (lower growth, late collections, higher churn). The pessimistic one is mandatory.
4. **When action is needed**: month in which cash falls below the critical threshold in the three
   scenarios, and the 2-3 available levers (costs, collections, financing). How much to raise and on
   what terms is a proposal for the CEO.

## Output format
```markdown
---
zone: finance
tier: 🔴
type: burn-analysis
---
# Burn and runway — {YYYY-MM-DD}
Cash: … · Gross burn: … · Net burn: … · Runway: {n} months (base) / {n} (pessimistic)
## Scenarios   | Scenario | Assumptions | Burn | Runway |
## When to act and levers
## Sources and assumptions
```

## How it differs
`/finance cashflow` projects cash week by week over 3 months; here cash consumption and duration are
measured. The financing plan belongs to `/finance data-room` and `/finance investor-update`.

## Destination
`finance` zone (🔴) → `vault/finance/reports/burn-analysis-{YYYY-MM-DD}.md`. Never figures in commits or non-admin chat.
Commit (admin): `[finance] analysis: burn and runway {YYYY-MM-DD}`.

## Handoff
Runway <9 months → `ceo` (immediate alert) · hiring or price assumptions → `/finance scenario-analysis`.
