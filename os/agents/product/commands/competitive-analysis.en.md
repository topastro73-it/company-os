# /product competitive-analysis — Feature matrix vs a competitor

## Purpose
Compare the product with a competitor on features, to understand where to invest and where to
concede. It is a product analysis, not a messaging or sales one.

## Input
- Competitor (required). Optional: scope (one functional area).

## Steps
1. Load what already exists: `prodotto/competitors/` and `prodotto/roadmap.md`.
2. **Competitor profile** from cited public sources: target, features, public price, strengths and
   weaknesses. Every claim has a source and a date; what cannot be verified is marked "not
   verified".
3. **Feature matrix** (us vs them): for each feature ✅ present · 🟡 partial · ❌ absent, with a note.
4. **Differentiators and gaps**: where we are ahead, where we are behind, what matters for the
   segment.
5. **Product recommendations**: where to invest, where to concede, what to watch; each with its
   trade-off. Link items to existing specs or roadmap entries.

## Output format
```markdown
---
zone: prodotto
tier: 🟡
type: competitive-analysis
competitor: {slug}
---
# Competitive analysis — {competitor} — {YYYY-MM-DD}

## Profile (with sources and dates)
## Feature matrix
| Feature | Us | {competitor} | Notes |
## Differentiators and gaps
## Product recommendations
```

## What it does not do
- It does not write positioning messages: `/marketing competitor-messaging`.
- It does not write the sales objection sheet: `/sales competitive-battlecard`.
- It does not decide where to invest: it proposes, direction belongs to the CEO.

## Destination
`prodotto` zone → `competitors/{competitor-slug}.md`.
Commit (admin): `[product] competitive: {competitor}`.

## Handoff
Messaging → `/marketing competitor-messaging` · objection sheet → `/sales competitive-battlecard` ·
strategic investment → `ceo`.
