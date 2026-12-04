# /sales pipeline-review — Narrative pipeline report

## Purpose
Analyze pipeline health in a dated report: coverage against target, distribution, velocity, risk,
actions to improve the forecast.

## Input
None; optional: segment or period.

## Steps
1. Scan `commerciale/opportunities/*.md` (the zone is the source of truth of the pipeline; the
   external CRM is a mirror).
2. **Compute health**: coverage vs target (goal in `direzione`), distribution by stage and by
   segment, conversion and velocity (from `opened`, `expected-close` and the activity history).
   Probability and weighted value follow the agent's stage map, never by hand.
3. **Cross-check** with the segment funnel (`commerciale/target-funnel.md`) for consistency.
4. **At-risk deals** (aging 🔴🟠, high blocker, overdue next steps) and deals that can be
   accelerated.
5. **Where the risk concentrates** (stage, owner, segment) and whether the pipeline is enough for the
   target.
6. **Concrete actions** to improve the forecast, each with owner and date.

## Output format
```markdown
---
zone: commerciale
tier: 🟡
type: pipeline-review
---
# Pipeline review — {YYYY-MM-DD}

## Summary (3 lines)    ## Coverage and distribution
## Conversion and velocity   ## At-risk / acceleratable deals
## Risk concentration   ## Actions (owner, date)
```

## What it does not do
- It does not regenerate `PIPELINE.md`: the instant overview is `/sales board`; this is a narrative,
  dated analysis.
- It does not analyze a single deal (`/sales deal-review`) and does not modify opportunities.
- Signed-contract amounts: aggregated references only, never the 🔴 detail.

## Destination
`commerciale` zone → `reviews/pipeline-review-{YYYY-MM-DD}.md`.
Commit (admin): `[sales] review: pipeline {YYYY-MM-DD}`.

## Handoff
Strategic deal or discount → `ceo` · pipeline target to revise → `finance`.
