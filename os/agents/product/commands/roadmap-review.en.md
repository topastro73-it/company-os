# /product roadmap-review — Roadmap review

## Purpose
Assess whether the roadmap is balanced and consistent with the strategy, and propose justified
adjustments.

## Input
None; optional: horizon (default: current and next quarter).

## Steps
1. **Spec status check** on `prodotto/specs/INDEX.md` (stale specs: ask for confirmation before
   proceeding, then update frontmatter and INDEX).
2. Load `prodotto/roadmap.md` and the vision and OKRs from `direzione`.
3. **Map each initiative** to the strategic pillars; initiatives that serve none are a finding.
4. **Assess the balance**: tech debt vs features, quick wins vs strategic bets, customer-driven vs
   vision-driven.
5. **Gaps and risks**: pillars not covered, sequencing and dependency risks (technical ones too: ask
   `cto`).
6. **Adjustment recommendations**: max 5, each with an explicit trade-off. Changes of vision or
   pricing belong to the CEO.

## Output format
```markdown
---
zone: prodotto
tier: 🟡
type: roadmap-review
---
# Roadmap review — {YYYY-MM-DD}

## Initiatives → pillars map
## Balance
## Gaps and sequencing risks
## Recommendations (max 5, with trade-offs)
```

## What it does not do
- It does not reprioritize the backlog: that is `/product prioritize` (RICE).
- It does not modify `roadmap.md`: it proposes, and the change goes through the approval of its owner.
- It does not promise dates to partners: quarters only.

## Destination
`prodotto` zone → `roadmap-reviews/roadmap-review-{YYYY-MM-DD}.md`.
Commit (admin): `[product] review: roadmap {YYYY-MM-DD}`.

## Handoff
Decision on vision or strategic priorities → `ceo` · technical sequencing impact → `cto`.
