# /finance pricing-model — Economic model of the price

## Purpose
Measure the financial effect of a price or packaging change: revenue, margins, conversion, churn.

## Input
- The hypothesized change (required).

## Steps
1. Load the framework from the `pricing-strategy` skill and the **official price list** from
   `vault/finance/pricing.md` (admin session only).
2. **Model the impact** of the change on revenue, margin, conversion, churn, average value per
   customer; assumptions are written down and marked "hypothesis" if not measured.
3. **Sensitivity**: at which price revenue is maximized, at which customers are lost.
4. **Comparison** with the market and competitors only with a cited public source.
5. **Recommend** with a 6-12 month projection and the signal that would reverse the change.

## Output format
```markdown
---
zone: finance
tier: 🔴
type: pricing-model
---
# Price model — {change} — {YYYY-MM-DD}
## Current price list and change   ## Assumptions
## Impact   | Metric | Today | After | Δ |
## Sensitivity   ## Recommendation (6-12 months)
```

## How it differs
The **official price list** stays in `vault/finance/pricing.md` and the `pricing-strategy` skill: this
command does not change it, it analyzes it. A quote for one opportunity is `/sales pricing-quote`.
It is not `/finance scenario-analysis` (generic variable) nor `/finance unit-economics`.

## Destination
`finance` zone (🔴) → `vault/finance/reports/pricing-model-{YYYY-MM-DD}.md`.
Commit (admin): `[finance] pricing: economic impact {YYYY-MM-DD}`.

## Handoff
Price decision → `ceo` (`/ceo decision`) · packaging → `product` · field feedback → `sales`.
