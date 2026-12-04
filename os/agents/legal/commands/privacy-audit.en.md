# /legal privacy-audit — Privacy and GDPR audit

## Purpose
Understand which personal data the company processes, on what legal basis, with what risks.

## Input
None. Recommended cadence: yearly, or after a new feature that processes personal data.

## Steps
1. Map the personal data: what is collected, where it is stored, who accesses it, for how long
   (from `zones/_root/context/` and `compliance/`).
2. Assess the legal basis of each processing (consent, contract, legitimate interest).
3. Verify: up-to-date privacy notice, cookie consent, agreements with vendors (DPA), data
   retention policy. DPAs are read only: verifying them stays with `compliance`. A vendor without an assessment is a flag: hand off to
   `/compliance vendor-assessment`.
4. List gaps and risks by severity, each with an action, an owner and a deadline.
5. Propose the remediation plan.

## Output format
A markdown file with frontmatter `zone: compliance`, `tier: 🟡`, `type: privacy-audit`, then
processing map, legal bases, gaps by severity and remediation plan. At the end the disclaimer:
"Internal analysis. Have a professional validate it."

## Destination
`compliance` zone → `legal/privacy-audit-{YYYY-MM-DD}.md`.
Commit (admin): `[legal] privacy: GDPR audit {YYYY-MM-DD}`.

## Handoff
Technical gaps → `cto` · vendors → `compliance` · critical risks → `ceo`.
