# /finance unit-economics — Unit economics

## Purpose
Calculate what it costs to acquire a customer and what the customer is worth, and where to act to
improve.

## Input
None; optional: channel or segment.

## Steps
1. **Load the data**: sales and marketing costs, new customers per period (zones `commerciale` and
   `marketing`), recurring revenue and churn, gross margin from `vault/finance/`.
2. **Compute**: acquisition cost (per channel if the data allows), lifetime value, the ratio between
   the two, payback period, gross margin per customer. Every formula is written in the report.
3. **Compare with industry references** only if the source is cited; otherwise do not compare.
4. **Levers**: lower acquisition cost, raise value, reduce churn, each with its estimated effect.
5. **Trend** month on month, with missing data declared.

## Output format
```markdown
---
zone: finance
tier: 🔴
type: unit-economics
---
# Unit economics — {YYYY-MM-DD}
## Metrics   | Metric | Value | Formula | Source |
## Comparison (with source) and trend
## Levers to improve
## Missing data
```

## How it differs
It is not the financial model (`/finance financial-model`, which projects P&L and cash) nor the
customer-base health metrics (skill `metrics-tracking`): here a single customer is measured.

## Destination
`finance` zone (🔴) → `vault/finance/reports/unit-economics-{YYYY-MM-DD}.md`.
Commit (admin): `[finance] metrics: unit economics {YYYY-MM-DD}`.

## Handoff
Acquisition levers → `sales` and `marketing` · churn levers → `delivery`.
