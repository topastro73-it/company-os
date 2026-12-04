# /ceo reflect — Five strategic questions

## Purpose
Give the CEO 15 minutes of guided reflection: 5 non-obvious questions, each anchored to a zone data
point, that challenge implicit assumptions.

## Input
None.

## Steps
1. **Load the strategic context** (read-only): vision and OKRs in `direzione`, metrics in the zone
   snapshots, segments and competitors (`commerciale`, `marketing`), latest decisions in
   `direzione/decisions/`, economic figures from `vault/finance/`.
2. **Generate 5 questions** on the company's current state, choosing among these areas: product-market
   fit, go-to-market, competition, team, numbers, timing. Each question must be: non-obvious,
   provocative, actionable (the answer leads to a decision), data-based.
3. **Anchor each question** to a data point, citing the path of the zone file it comes from. A
   question with no citable data is dropped and replaced.
4. **After the answers** summarize the takeaways; if a decision emerges, suggest `/ceo decision`; if a
   priority change emerges, suggest `/ceo okr-review`.

## Output format (in chat, not a file)
```
STRATEGIC REFLECTION — {date}

1. [question]
   Why I ask: [data] (source: {path})
… (5 questions)
```

## What it does not do
- It takes no decisions and records none: those go through `/ceo decision`.
- It does not review OKRs (`/ceo okr-review`) or close the quarter (`/ceo quarterly-review`).
- It writes no file; takeaways stay in chat and, if the CEO wants, in the `/ceo close` log.

## Destination
Chat only. No file.
