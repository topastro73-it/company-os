# /hr onboarding-plan — Onboarding plan

## Purpose
A 30-60-90 day plan for a new team member, with success criteria for each milestone.

## Input
The role (e.g. `/hr onboarding-plan sales-manager`).

## Steps
1. Generate the plan:
   - First week: setup, access, team introductions, company context.
   - Days 1-30: learning, first guided tasks, buddy assignment.
   - Days 31-60: growing ownership, first autonomous results.
   - Days 61-90: full ownership, first review.
2. A checklist for each phase.
3. List the documents to read: `zones/_root/context/`, strategy and roadmap of the zones.
4. Define the success criteria for each milestone.
5. Include security training and the policies to sign, and note where the evidence is filed
   (`compliance/evidence/`).
6. You do not grant access: in the first week write "access activated with
   `/admin onboard-person`".

## Output format
A markdown file with frontmatter `zone: direzione`, `tier: 🟡`, `type: onboarding-plan`, then the
four phases with checklists and success criteria.

## Destination
`direzione` zone → `team/onboarding/{role-slug}.md`.
Commit (admin): `[hr] onboarding: plan for {role}`.

## Handoff
Access activation → `admin` (`/admin onboard-person`) · training evidence → `compliance`.
