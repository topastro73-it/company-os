# /finance scenario-analysis — "What if" scenario

## Purpose
Measure the effect of a variable (growth, churn, hiring, price change, a large customer lost or won)
on revenue, costs, runway and profitability.

## Input
- The variable or the "what if…" question (required).

## Steps
1. **Define the variable** and its range, with the assumptions written down.
2. **Model three scenarios**: base, optimistic, pessimistic, starting from the data in `vault/finance/`
   and the weighted pipeline of the `commerciale` zone.
3. **For each scenario**: effect on revenue, costs, runway, profitability.
4. **Critical points**: breakeven, point of no return, major risks.
5. **Recommend** which scenario to plan for and which signals trigger a change of plan. Never a
   forecast as a certainty: ranges and assumptions.

## Output format
```markdown
---
zone: finance
tier: 🔴
type: scenario-analysis
---
# Scenario — {topic} — {YYYY-MM-DD}
## Variable and assumptions
## Scenarios   | Scenario | Revenue | Costs | Runway | Profitability |
## Critical points
## Recommendation and signals to change plan
```

## How it differs
`/finance burn-analysis` captures current consumption; `/finance cashflow` projects cash over 3
months with a fixed pessimistic scenario; here a chosen variable is tested, with three tailored
scenarios.

## Destination
`finance` zone (🔴) → `vault/finance/reports/scenario-{slug}.md`.
Commit (admin): `[finance] scenario: {topic}`.

## Handoff
Spending or strategic decision → `ceo` · price impact → `/finance pricing-model`.
