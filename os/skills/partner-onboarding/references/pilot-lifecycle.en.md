# Pilot customer lifecycle

Generic block for phases 1 to 3 of the onboarding: how a customer moves from prospect to active
customer of the partner. It applies to any product: «usage» is the first useful action taken with
the platform (a report, a proposal, a campaign, an analysis), not just any login.

## States

| State | Who they are | They enter when | They leave when |
|-------|--------------|-----------------|-----------------|
| Prospect | Company on the partner's target list, not yet contacted or not replying | It is validated and prioritised (task 2.6) | It accepts a free assessment or demo |
| Pilot customer | Has agreed to try the platform with the partner | The partner imports it into the platform (task 1.4) | It has completed first usage and seen the report |
| Active customer | Uses the platform regularly and has a commercial agreement | First agreement or accepted proposal | Stops using it for 30 days (becomes «at risk» in `customer-success`) |
| Lost | Declined or has not replied for over 30 days after the report | Outcome recorded with the reason | Never: a new contact restarts as a prospect |

## Measures

- **First usage**: days between importing the pilot customer and the first useful action. Target: 7 days (task 1.4).
- **Usage at 30 days**: share of pilot customers with at least one action in the last 30 days.
- **Assessment/demo → deal conversion**: active customers over the total assessments or demos sent (task 4.1).

## Rules

1. Each pilot customer has one state at a time, updated in the partner record.
2. The product type and customer segments are not written here: they live in the instance config (`config/company.yaml`).
3. A pilot customer with no first usage after 14 days is a blocker to flag in the partner `status`.
4. The kickoff deck and the results restitution deck are instance materials: if they do not exist, prepare them from the `90-Condivisi` zone template.
