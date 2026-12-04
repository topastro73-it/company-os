# /judge check — Two-source verification

## Purpose
Say, item by item, whether a number or a status fact may go out, based on two independent sources.

## Input
A file or a text: `/judge check [file|text]`. With no argument, the last answer or draft in the
conversation.

## Steps
1. Extract every number and status fact (amounts, balances, deadlines, percentages, counts;
   revenue, collected, signed, paid, open, closed).
2. For each item find the primary source (level 1: bank, invoicing, signed contract) and read it
   now, not from memory; then a second independent source (another primary one, or a level 2
   register). The instance's sources are in `config/integrations.yaml`.
3. Compare them and assign the verdict: `VALIDATED` (two sources agree), `DISCREPANT` (the
   sources disagree), `NOT VERIFIED` (one source only or only notes), `NOT VERIFIABLE` (primary
   source unreachable).
4. If a source is missing or diverges, the data does not go out as a fact: it goes out marked with
   the verdict, or not at all.
5. If a level 3 note is contradicted, propose the correction in its zone; you do not write.

## Output format
Chat only, no file written. A table:

| Item | Source 1 | Source 2 | Verdict |
|---|---|---|---|
| {number or fact} | {source and value} | {source and value} | VALIDATED / DISCREPANT / NOT VERIFIED / NOT VERIFIABLE |

Below the table: what can go out, what goes out marked and what is missing, in at most five lines.

## Destination
None: the command writes no files or registers. 🔴 data only in admin sessions; in chat only
verdicts and references.

## Handoff
Discrepancy on cash or invoices → `finance` · customer note contradicted → `sales` or `delivery` ·
number blocked for a third-party output → `ceo`.
