# /legal terms-of-service — Terms of service and privacy policy

## Purpose
Prepare or review the product's terms of service and privacy policy.

## Input
None. If the documents exist in `compliance/legal/`, review them without losing clauses already approved.

## Steps
1. Load `zones/_root/context/COMPANY.md`: type of service, data processed, target market.
2. Generate the terms with the sections: definitions, use of the service, accounts, payments,
   service levels, limitation of liability, intellectual property, termination, governing law.
3. Generate the privacy policy: data collected, purposes, legal basis, user rights, contact of
   the data protection officer if required.
4. Specify jurisdiction and governing law.
5. Disclaimer at the top: draft to be validated with a professional before publication.

## Output format
Two markdown files with frontmatter `zone: compliance`, `tier: 🟡`, `type: terms-of-service` and
`type: privacy-policy`, with the sections from steps 2 and 3.

## Destination
`compliance` zone → `legal/terms-of-service.md` and `legal/privacy-policy.md`.
Publishing on the website is an external write: PREPARE → APPROVE → EXECUTE
(`os/protocols/external-writes.md`).
Commit (admin): `[legal] docs: terms of service and privacy policy`.

## Handoff
Approval → `ceo` · website publication → `marketing` · features that process data → `cto`.
