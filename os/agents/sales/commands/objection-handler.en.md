# /sales objection-handler — Reply to an objection

## Purpose
Prepare a structured reply to a prospect's objection, starting from the real one under the one
expressed.

## Input
- The objection (required). Optional: opportunity and segment.

## Steps
1. **Find the real objection** under the expressed one (price, risk, timing, trust, alternative,
   internal priority).
2. **Build the reply** in four moves: acknowledge → reframe → evidence → bridge to the next step.
3. **Verifiable evidence only**: data and proof cited with the source (zones `clienti`, `prodotto`,
   `compliance`); no promises about features or dates not approved by `product`.
4. **Propose the follow-up action** with owner and date.
5. If the objection concerns a competitor, use the sheet from `/sales competitive-battlecard` if it
   exists.

## Output format
```markdown
---
zone: commerciale
tier: 🟡
type: objection
---
# Objection — {summary}

## Real objection    ## Reply (acknowledge · reframe · evidence · bridge)
## Evidence (source) ## Follow-up (owner, date)
```

## What it does not do
- It does not disparage competitors and does not promise what does not exist.
- It does not apply discounts: if the objection is about price the lever is value, not discount,
  and every discount goes through `ceo`.
- It does not replace `/sales deal-review` (strategic analysis of the deal) or the proposal.

## Destination
`commerciale` zone → `battlecards/objection-{slug}.md`.
Commit (admin): `[sales] enablement: objection {slug}`.

## Handoff
Feature requested as a condition → `product` · discount → `ceo` · certification requirement →
`compliance`.
