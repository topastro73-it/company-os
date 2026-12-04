# /hr compensation-benchmark — Compensation benchmark 🔴

## Purpose
A compensation benchmark for a role: market ranges, equity, benefits.

## Input
The role (e.g. `/hr compensation-benchmark product-designer`).

## Steps
1. Check that you are in an admin session: compensation data is 🔴 and lives only in `vault/hr/`.
   Otherwise stop and say so.
2. Define level, location, sector and company stage, reading them from `zones/_root/context/COMPANY.md`.
3. Research the market ranges (base, variable, equity); cite sources and date.
4. Propose the range for the company, the equity package and the benefits.
5. Compare with the available budget: if needed, hand `finance` only the aggregate, never
   named compensation.
6. If a recorded decision on compensation or structure exists for this role, cite it and say
   what changes.

## Output format
A markdown file with frontmatter `tier: 🔴`, `type: compensation-benchmark`, then ranges, equity,
benefits, sources and date.

## Destination
`vault/hr/comp-benchmark-{role-slug}.md` (never in a shared zone; management documents cite
only approved bands and aggregates).
Commit (admin): `[hr] compensation: benchmark for {role}`.

## Handoff
Band to approve → `ceo` · budget impact → `finance` (aggregates only).
