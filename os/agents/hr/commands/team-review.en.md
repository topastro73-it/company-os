# /hr team-review — Team analysis

## Purpose
Understand whether the team has the right people for the goals: capacity, gaps, risks, wellbeing, structure.

## Input
None. Recommended cadence: quarterly, or before a hiring plan.

## Steps
1. Analyze the current team from `team/org-chart.md`: roles covered, gaps, capacity, skills matrix.
2. Compare with the roadmap and OKRs in `strategy/`: are the right people in place for the goals?
3. Identify risks: single points of failure, overload, attrition risk.
4. Propose necessary hires, reorganizations, training.
5. Cite only roles and aggregates: no compensation and no named performance judgments.

## Output format
```markdown
---
zone: direzione
tier: 🟡
type: team-review
---
# Team review — {YYYY-MM-DD}

## Coverage and gaps
## Risks
## Proposals (max 5, each with owner and deadline)
```

## Destination
`direzione` zone → `team/reviews/team-review-{YYYY-MM-DD}.md`.
Commit (admin): `[hr] review: team analysis {YYYY-MM-DD}`.

## Handoff
Hires → `/hr hiring-profile` · budget → `finance` · structure decisions → `ceo`.
