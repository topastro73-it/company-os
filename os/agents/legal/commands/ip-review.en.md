# /legal ip-review — Intellectual property review

## Purpose
Know what the company owns in terms of intellectual property, how it is protected and where the risks are.

## Input
None. Recommended cadence: yearly.

## Steps
1. Inventory: source code, trademarks, patents, trade secrets, content.
2. Protection status: what is protected, what is not, what should be.
3. Risks: open-source dependency licenses, assignment of intellectual property from founders and
   external contributors, confidentiality agreements with people. Signed contracts are cited by
   reference, never by content.
4. Recommendations: registrations to file, agreements to sign, checks to schedule.

## Output format
A markdown file with frontmatter `zone: compliance`, `tier: 🟡`, `type: ip-review`, then inventory,
protection status, risks and recommendations with owner and deadline. The disclaimer at the end.

## Destination
`compliance` zone → `legal/ip-review-{YYYY-MM-DD}.md`.
Commit (admin): `[legal] ip: intellectual property review {YYYY-MM-DD}`.

## Handoff
Code licenses → `cto` · agreements with people → `hr` · cost of registrations → `finance`.
