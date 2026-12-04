# /ceo pending — What is waiting for the CEO

## Purpose
List in one pass everything that is waiting for the CEO beyond approvals: expired or expiring
promises, requested data not yet provided, replies owed.

## Input
None.

## Steps
1. **Scan the CEO backlogs** (read-only):
   - `direzione/ceo-commitments.md` — open promises and requested data not provided
   - `direzione/ceo-cadence.md` — follow-ups with a past deadline
   - `clienti` — partners with active alerts (from the snapshot)
2. **Group by type and urgency**: broken promises, requested data, overdue follow-ups, replies owed
   to people or agents, partners in alert.
3. **Answer in chat** with one table per group (what, for how many days, to whom, impact if it
   stays stuck) and the total number of items waiting.
4. Close with: "what do you want to close now?".

## What it does not do
- It does not redo approvals: proposed decisions (`Proposal` state) are in `operating-rhythm` `approvals`, not here.
- It is not the cross-zone tracker of `/cos follow-up-tracker` and not the briefing of `/ceo start`.
- It writes no file and does not change the state of any item: to skip one use `/ceo skip`.

## Destination
Chat only. No file.
