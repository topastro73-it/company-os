# Glossary and generic segments

Neutral vocabulary for the Health Score model, valid for any kind of company and partner.
Real segment terms (industries, sizes, channels) live in the instance config and in
`company/commerciale/segments.md`; this file only fixes how to read the indicators.

## Terms used in the indicators

| Term | Meaning | Where it is measured |
|------|---------|----------------------|
| Customer | Whoever pays the company directly | CRM, invoicing |
| Partner | Whoever resells, integrates or brings customers to the company | Record in `20-Clienti/{slug}/overview.md` |
| User / end customer | Whoever uses the product through the customer or partner | Platform |
| Contact | The person at the customer or partner who talks to us and drives the work | CRM |
| Activity | A concrete action taken with the product: proposal, report, campaign, login | Platform, CRM |
| Usage | The share of onboarded users who take at least one action in 30 days | Platform |

## Generic segments

They help choose the action plan when the Health Score alone is not enough.

| Segment | How to recognise it | Special attention |
|---------|---------------------|-------------------|
| Strategic | High revenue or influence, few users but very visible | Quarterly review and QBR always; faster escalation |
| Standard | Medium revenue, regular usage | Monitoring with `alert-check`, training on request |
| Volume | Many users, low revenue per user | Mass interventions (webinars, guides) rather than single calls |
| Onboarding | Less than 90 days since the contract | Usage indicators do not apply yet: follow the activation steps |
| Expiring | Renewal within 60 days | Renewal comes first, whatever the score |

## How to use them

1. Assign a segment in the partner or customer record.
2. Read the score with the segment in mind: a partner in onboarding with a low score is not at risk.
3. If two segments overlap, the more urgent one wins (expiring, then onboarding).
