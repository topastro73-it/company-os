# /ceo skip — Knowingly skip an item

## Purpose
Let the CEO say "not now" to an item (decision, requested data, follow-up, promise) so that it stops
appearing in briefings, without losing it.

## Input
- The item to skip (required).

## Steps
1. Identify the item (decision, requested data, follow-up, promise) and the file that holds it.
2. **Check the cap**: at most 3 skipped items per week; beyond that, say so and ask for explicit
   confirmation. The end-of-week summary highlights the skips.
3. **Check who is waiting**: if another agent was waiting, flag "`{agent}` was waiting for this to
   {action}: do I proceed without it?" before recording.
4. Record in `direzione/ceo-commitments.md` the item as "knowingly skipped" with the date.
5. Confirm to the CEO in one line.

## What it does not do
- It deletes nothing: the item stays archived in the file and the CEO can recover it.
- It does not skip decisions already recorded in `direzione/decisions/`: those are immutable.
- It does not replace `/ceo pending` (which lists) or `/cos follow-up-tracker` (which tracks across
  zones).

## Destination
`direzione` zone → `ceo-commitments.md` (the item's section, status `skipped`). No report file.
