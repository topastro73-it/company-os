# /cos decision-review — Decisions to re-evaluate

## Purpose
Answer "which decisions need re-evaluating?": decisions past their review date, with overdue or still
open follow-ups, and decisions taken verbally but never formalized.

## Input
None; optional: period or topic.

## Steps
1. **Load the decisions** of the `direzione` zone (`decisions/*.md`, format in
   `os/protocols/decisions.md`). For each, extract ID, title, date, owner, status (Proposal,
   Approved, Superseded), `Review date`, follow-ups (`[ ]` open, `[x]` closed), declared consequences.
   `Superseded` decisions are skipped.
2. **Classify** into four groups:
   - 🔴 review date passed and no review recorded
   - 🟠 at least one `[ ]` follow-up with a past deadline
   - 🟡 follow-ups still open but not overdue
   - 🟢 in order (future review, follow-ups closed or in progress)
3. **For each 🔴 and 🟠 decision** write: what was decided, what changed in the context (new data,
   new situation, citing the zone source) and a recommendation: confirm, revise, or supersede with a
   new decision.
4. **Implicit decisions**: look in zone reports (QBR, postmortem, review) for phrases such as "we
   decided" or "we chose"; if the choice binds the future and is not in `decisions/`, flag it "to
   formalize" with the source.
5. Close with explicit next steps and owners.

## Output format
```markdown
---
zone: direzione
tier: 🟡
type: report
---
# Decision review — {YYYY-MM-DD}

## 🔴 Review date passed       | ID | Title | Review date | Action |
## 🟠 Overdue follow-ups       | ID | Title | Follow-up | Owner | Action |
## 🟡 Open follow-ups          | ID | Title | Follow-up | Owner | Deadline |
## 🟢 In order                 | ID | Title | Next review |
## Implicit decisions to formalize
## Next steps (owner)
```

## What it does not do
- It does not modify or supersede any decision: they are immutable, the proposal to revisit one goes
  to `/ceo decision`, which decides.
- It is not the follow-up tracker across all sources (`/cos follow-up-tracker`) or the workstream
  traffic light (`/cos status-check`): here only the life cycle of decisions is examined.

## Destination
`direzione` zone → `briefing/decision-review-{YYYY-MM-DD}.md`.
Commit (admin): `[cos] report: decision review {YYYY-MM-DD}`.

## Handoff
Revisit or supersede a decision → `/ceo decision` · overdue technical follow-up → `cto`.
