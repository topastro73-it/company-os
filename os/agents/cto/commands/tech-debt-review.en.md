# /cto tech-debt-review — Tech debt and reduction plan

## Purpose
Catalog the known technical debt, estimate how much it slows work down and propose a reduction plan
with dedicated time and priorities.

## Input
None; optional: area (code, infrastructure, dependencies, tests, documentation).

## Steps
1. **Catalog the known debt** by area: code, infrastructure, dependencies, tests, documentation.
   Start from the ADRs in `prodotto/adr/`, the reviews in `prodotto/reviews/` and the postmortems in
   `prodotto/postmortem/`; every item cites its source.
2. **For each item**: description, impact if unresolved, effort to fix it (S/M/L), urgency.
3. **Estimate the "interest rate"**: how much it slows work down each cycle; state that it is an
   estimate and on what data it rests.
4. **Quick wins vs strategic investments**: separate what closes quickly from what needs a decision.
5. **Reduction plan**: how much capacity to dedicate each cycle (e.g. a fixed share), with priority
   order and proposed owner. Items that change the architecture open an ADR (`/cto tech-decision`).

## Output format
```markdown
---
zone: prodotto
tier: 🟡
type: tech-debt-review
---
# Tech debt — {YYYY-MM-DD}

## Catalog      | Area | Item | Impact | Effort | Urgency | Source |
## Interest rate (estimate, data)
## Quick wins / strategic investments
## Reduction plan (share, order, owner)
## ADRs to open
```

## What it does not do
- It is not an architecture review (`/cto architecture-review`: structural choices) or a security
  review (`/cto security-review`): here the cost of accumulated debt is measured.
- It does not schedule work in the backlog: it proposes to `product`.

## Destination
`prodotto` zone → `reviews/tech-debt-{YYYY-MM-DD}.md`.
Commit (admin): `[cto] review: tech debt {YYYY-MM-DD}`.

## Handoff
Work to schedule → `product` (backlog) · structural choices → `/cto tech-decision` ·
critical risk → `ceo`.
