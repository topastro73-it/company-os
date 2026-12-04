# /sales competitive-battlecard — Competitor sheet for calls

## Purpose
Give the salesperson a short sheet to use in calls against a competitor: strengths and weaknesses,
differentiators, questions to ask, recurring objections.

## Input
- Competitor (required).

## Steps
1. Load what exists: `commerciale/battlecards/{competitor}.md` if present; the feature matrix from
   `/product competitive-analysis` (`prodotto/competitors/`) and the messaging from
   `/marketing competitor-messaging` (`marketing/brand/`) as sources, without rewriting them.
2. **Structure the sheet** for use in calls:
   - competitor overview (1-2 sentences)
   - THEIR strengths (honest)
   - THEIR weaknesses
   - OUR key differentiators
   - questions to ask the prospect that highlight the competitor's gaps
   - common objections and replies
   - win/loss pattern: when we win and when we lose (from the closed opportunities in
     `commerciale/opportunities/`)
3. **Tone**: factual, never aggressive; win on your own merits.
4. Every statement about the competitor has a public source and a date; the rest is "not verified".

## Output format
```markdown
---
zone: commerciale
tier: 🟡
type: battlecard
competitor: {slug}
last-updated: YYYY-MM-DD
---
# Battlecard — {competitor}

## Overview          ## Their strengths         ## Their weaknesses
## Our differentiators      ## Questions to ask  ## Objections and replies
## When we win / lose
```

## What it does not do
- It is not the product analysis (`/product competitive-analysis`) or the positioning
  (`/marketing competitor-messaging`): it uses them as sources.
- It does not disparage: no unverifiable statement about the competitor.

## Destination
`commerciale` zone → `battlecards/{competitor-slug}.md`.
Commit (admin): `[sales] battlecard: {competitor}`.

## Handoff
Feature gaps that emerge → `product` · messaging → `marketing`.
