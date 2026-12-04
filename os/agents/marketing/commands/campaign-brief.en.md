# /marketing campaign-brief — Campaign brief

## Purpose
Give whoever runs a campaign a structured brief: measurable goal, target, message, channels, budget,
timing and KPIs.

## Input
- Campaign (required), goal, target segment.

## Steps
1. Load tone of voice and positioning (`marketing/brand/`), the current editorial plan
   (`marketing/content/`) and, if the campaign concerns a feature, its status in `prodotto`.
2. **Define**: goal (a number, a date), target and persona, main message and proof, channels,
   budget, calendar, KPIs and how they are measured.
3. **Verify the claims**: every statement about a feature is shipped; every number has a source; no
   promises about what does not exist yet.
4. List what is needed from others (content, data, approvals) with owner and date.
5. The budget is a proposal: real spending goes through `finance` and the CEO according to the
   thresholds.

## Output format
```markdown
---
zone: marketing
tier: 🟡
type: campaign-brief
status: draft
---
# Brief — {campaign}

## Goal and KPIs     ## Target and persona
## Message and proof ## Channels and calendar
## Budget (proposal) ## Dependencies (owner, date)
```

## What it does not do
- It does not write the content: `/marketing write-post`, `/marketing sequence`.
- It does not plan a feature launch (`/marketing launch-plan`) or the editorial calendar
  (`/marketing content-plan`).
- It launches and publishes nothing: every external send follows `os/protocols/external-writes.md`.

## Destination
`marketing` zone → `content/campaign-brief-{slug}.md`.
Commit (admin): `[marketing] campaign: brief {slug}`.

## Handoff
Content → `/marketing write-post` · budget → `finance` · sales enablement → `sales`.
