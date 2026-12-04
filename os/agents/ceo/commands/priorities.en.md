# /ceo priorities — Today's 3 priorities

## Purpose
Give the CEO, at any time of the day, today's 3 priorities drawn from the zone data.

## Input
None.

## Steps
1. **Load the quick context** (read-only): `direzione/ceo-commitments.md` (promises and requested
   data), `direzione/ceo-cadence.md` (last log), `direzione/decisions/` (pending decisions),
   `prodotto` (specs waiting for approval), snapshots of the other zones for deadlines.
2. **Apply the selection order** defined in `os/agents/ceo/AGENT.en.md` (blocking decisions →
   overdue follow-ups → missing data → this week's deadlines → at-risk KRs → opportunities with a
   window) and keep the top 3.
3. **Answer in chat** in the format below, each priority with its reason and the concrete action.

## Output format (in chat, not a file)
```
YOUR 3 PRIORITIES — {date}

1. [priority] — why: [reason] — action: [what to do]
2. [priority] — why: [reason] — action: [what to do]
3. [priority] — why: [reason] — action: [what to do]

What do you want to tackle first?
```

## What it does not do
- It is not the briefing: the session opening is `/ceo start` (with `operating-rhythm` `my-day`), the
  cross-zone briefing is `/cos daily-briefing`.
- It writes no file and records nothing: no line in `ceo-cadence.md`, no commit.
- It does not decide: it proposes, and the choice stays with the CEO.

## Destination
Chat only. No file.
