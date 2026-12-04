# /hr hiring-profile — Hiring profile

## Purpose
A complete profile for an open position: why it is needed, what the person will do, how to select.

## Input
The role (e.g. `/hr hiring-profile backend-engineer`) or the phrase "I need to hire a …".

## Steps
1. Load the context: why the role is needed, what it will do, how it fits in `team/org-chart.md`
   and `team/hiring-plan.md`, which OKR in `strategy/` it serves.
2. Generate title, level, reporting line, responsibilities (5-7), must-have and nice-to-have
   requirements.
3. Define the selection process: stages, who interviews, criteria, scorecard.
4. Compensation range and equity: **do not write them here**. If needed, ask for
   `/hr compensation-benchmark` (data in `vault/hr/`) and in the profile write only "band approved
   by the CEO".
5. Target timeline: posting → screening → interviews → offer.
6. Check that the criteria are about skills and values, never personal characteristics.

## Output format
A markdown file with frontmatter `zone: direzione`, `tier: 🟡`, `type: hiring-profile`, then the
sections from steps 2, 3 and 5.

## Destination
`direzione` zone → `team/roles/{role-slug}.md`.
Commit (admin): `[hr] hiring: profile for {role}`.

## Handoff
Role to approve → `ceo` · budget → `finance` · technical profile → `cto` · contract → `legal`.
