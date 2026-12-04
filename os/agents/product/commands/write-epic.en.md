# /product write-epic — Epic

## Purpose
Group several specs and tasks into an epic with outcome, scope and an epic-level Definition of Done.

## Input
- The epic to write (required).

## Steps
1. **Spec status check** on `prodotto/specs/INDEX.md` (stale: ask for confirmation, then update).
2. **Load the context**: vision and OKRs from `direzione` for strategic alignment,
   `prodotto/roadmap.md` for the position in the roadmap, segments and users involved, related PRDs in
   `prodotto/specs/`.
3. **Write the epic**:
   - **Why**: business or product problem
   - **Expected outcome**: one sentence, from the user's and the business's point of view
   - **Users involved**: which user levels (see `os/agents/product/AGENT.en.md`)
   - **Scope**: explicit in scope and out of scope
   - **Feature tasks**: user stories with priority and links to existing specs
   - **Functional dependencies**: what must already be operational (functional, not technical)
   - **Constraints**: compliance, UX, performance, deadline (in quarters)
   - **Definition of Done** at epic level
4. **Link the PRDs** already written for the included tasks; for the missing ones propose
   `/product write-spec`.
5. Update `prodotto/specs/INDEX.md`.

## Output format
```markdown
---
zone: prodotto
tier: 🟡
type: epic
status: draft
last-updated: YYYY-MM-DD
---
# Epic — {name}
## Why               ## Expected outcome
## Users involved    ## Scope (in / out)
## Feature tasks     | Task | Priority | Spec |
## Functional dependencies   ## Constraints
## Definition of Done
```

## What it does not do
- It does not write the PRDs of the tasks (`/product write-spec`) and does not reprioritize the
  backlog (`/product prioritize`).
- It does not create the epic in ClickUp: that write is `/product sync-clickup`, with PREPARE →
  APPROVE → EXECUTE (`os/protocols/external-writes.md`).

## Destination
`prodotto` zone → `specs/epic-{slug}.md`.
Commit (admin): `[product] epic: {name}`.

## Handoff
Technical dependencies and overall estimate → `cto` · operational tracking → `cos`.
