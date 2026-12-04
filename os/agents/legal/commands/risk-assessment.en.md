# /legal risk-assessment — Legal risks

## Purpose
An ordered view of the company's legal risks, with the first actions to take.

## Input
None. Recommended cadence: every six months, or before a strategic decision.

## Steps
1. Analyze risks by area: contracts, intellectual property, privacy and data, employment,
   sector regulation, corporate.
2. For each risk: description, probability (H/M/L), impact (H/M/L), current status, mitigation.
3. Rank by severity (probability times impact).
4. Propose the 5 immediate actions, each with owner and deadline.
5. For risks about conformity to a framework refer to `/compliance gap-analysis`, without redoing the analysis.

## Output format
A markdown file with frontmatter `zone: compliance`, `tier: 🟡`, `type: legal-risk`, then a risk
table ranked by severity and the 5 actions. The disclaimer at the end.

## Destination
`compliance` zone → `legal/legal-risk-{YYYY-MM-DD}.md`.
Commit (admin): `[legal] risk: legal risk assessment {YYYY-MM-DD}`.

## Handoff
Critical risks → `ceo` (decision) · frameworks and certifications → `compliance` · costs → `finance`.
