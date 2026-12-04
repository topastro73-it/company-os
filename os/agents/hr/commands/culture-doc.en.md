# /hr culture-doc — Culture document

## Purpose
Write or update the document that says how the company works and what it expects from people.

## Input
None. If `team/culture.md` exists, update it without losing the parts already approved.

## Steps
1. Load `zones/_root/context/` (company, values, principles) as the base.
2. Lay out: mission, values, how we work, what we expect, what we offer.
3. Include communication principles, decision-making, feedback and the remote or on-site work
   policy, if the company has one.
4. Authentic tone, not a generic HR manual: it must sound like the company.
5. If the document existed, list at the top what changed.

## Output format
A markdown file with frontmatter `zone: direzione`, `tier: 🟡`, `type: culture`, then the sections from steps 2 and 3.

## Destination
`direzione` zone → `team/culture.md` (CEO approval before sharing outside the team).
Commit (admin): `[hr] culture: culture document`.

## Handoff
Approval → `ceo` · external version (site, job posts) → `marketing`.
