# /sales pricing-quote — Quote from the price list

## Purpose
Produce the quote for a single opportunity, with the price breakdown, starting from the official
price list.

## Input
- Opportunity or account (required). Optional: users, modules, term.

## Steps
1. Load the opportunity in `commerciale/opportunities/` (value, stage, requirements, discount
   history).
2. **Read the official price list** (`vault/finance/pricing.md`, admin session only; packaging and
   discount rules in the `pricing-strategy` skill). No price list? Stop: ask `/finance pricing-model`
   or the CEO, do not invent prices.
3. **Pick the tier** that fits the customer (size, users, features needed) and compute the price from
   the price list.
4. **Apply only the standard discounts** the price list provides (e.g. annual or multi-year
   payment). Any other discount, or a deal above the CEO threshold, is not applied: it is flagged as
   a request and goes to `ceo`.
5. **Write the quote** with the breakdown (items, quantity, price, discounts, total, validity).
6. Consistency: each item points back to the price list; the included features are those available
   in `prodotto`.

## Output format
```markdown
---
zone: commerciale
tier: 🟡
type: quote
opportunity: {opp-slug}
status: draft
---
# Quote — {Customer} — {date}

## Items         | Item | Quantity | List price | Standard discount | Total |
## Terms         (term, validity, payment)
## Off-list discounts requested (if any, awaiting `ceo`)
```

## What it does not do
- It does not set or change the price list: that belongs to `finance` and the CEO (skill
  `pricing-strategy`).
- It is not the economic model of the price (`/finance pricing-model`) nor the full proposal
  (`/sales proposal`).
- It does not approve discounts and sends nothing to the customer: sending follows PREPARE →
  APPROVE → EXECUTE (`os/protocols/external-writes.md`).

## Destination
Draft: `commerciale` zone → `proposte-bozze/quote-{opp-slug}-vN.md`.
Final delivered: `clienti/{slug}` zone → `quote-{YYYY-MM-DD}.md`.
Commit (admin): `[sales] quote: {opp-slug}`.

## Handoff
Off-list discount or deal above threshold → `ceo` · missing price list → `finance` ·
contract → `compliance`.
