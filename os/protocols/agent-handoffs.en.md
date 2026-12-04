# Handoffs between agents

When one agent's work continues in another, the first always names the next agent and command
(rule 8 of "How to invoke an agent" in `os/agents/AGENTS.en.md`). This is the map of the
handoffs and the cross-cutting rules. The list of agents, with mission, base skills and commands,
is the generated index `os/agents/AGENTS.en.md`; the detail of each handoff is in the "Handoff"
section of the agent's `AGENT.en.md`.

## Map

```
sales ──won──────────▶ delivery (new-partner)      delivery ──expansion──▶ sales
sales ──won──────────▶ finance (invoicing)         delivery ──feature req─▶ product
sales ──feature req──▶ product (evaluate-request)  delivery ──critical────▶ ceo
sales ──contract─────▶ compliance (contract-review)
sales ──clauses──────▶ compliance                  sales ──privacy/ToS──▶ legal
product ──approved spec──▶ cto (estimate)          cto ──estimates/limits─▶ product
product ──compliance-impact▶ compliance            cto ──controls impact──▶ compliance
product ──shipped────▶ marketing (launch-plan)     cto ──critical risk────▶ ceo
marketing ──enablement▶ sales                      cto ──incident─────────▶ compliance + delivery
marketing ──security claim▶ compliance (check)     legal ──privacy gap────▶ cto
finance ──runway/deal▶ ceo                         compliance ──signature─▶ ceo
finance ──overdue────▶ sales (reminders)           compliance ──RFP───────▶ sales
finance ──vendor─────▶ compliance (assessment)     compliance ──tech gap──▶ cto
cos ──escalation─────▶ ceo (overdue P0, decisions) cos ──flags────────────▶ any agent
ceo ──direction──────▶ product / cto / sales / marketing / finance
ceo ──role/hiring────▶ hr                          hr ──role to approve───▶ ceo
hr ──person hired────▶ admin (onboard-person)      hr ──contract──────────▶ compliance
hr ──training/policy─▶ compliance                  hr ──hiring budget─────▶ finance
legal ──contract review▶ compliance (contract-review)
hr ──legal question──▶ legal                       legal ──people opinion▶ hr
compliance ──privacy/IP/ToS/legal risk▶ legal      legal ──strategic risk─▶ ceo
judge ◀──outgoing number or status fact── finance / sales / delivery / ceo / cos
judge ──discrepancy──▶ finance (realign)           judge ──blocked number─▶ ceo
judge ──Org-OS goal──▶ controller (stays theirs)
admin ──system───────▶ all (via osctl publish)
coo ──reports to─────▶ ceo (checkpoints, priorities, conflicts, budget)
coo ──catalog WOs────▶ finance / sales / cto / product (dispatch per wave)
coo ──criteria/verify▶ controller (criteria before the PLAN, verify at wave end)
controller ──outcomes▶ coo (checkpoint) · ceo (critical FAIL)
```

## Cross-cutting rules

- Deal above the threshold or with an off-list discount → `ceo`.
- DPAs, vendor assessment and GDPR evidence for certifications → `compliance`; privacy proper (legal bases, audit with `/legal privacy-audit`) → `legal`; contracts (commercial, partner, employment, vendor) → `compliance` (`contract-review`);
  intellectual property, terms of service and legal risk → `legal`,
  which refers every contract review or draft to `/compliance contract-review`.
- No date or feature promised without `product` and `cto`.
- A client's output only in `clienti/{slug}/`.
- Multi-role goals: ledger and work orders per `os/protocols/collaboration.md`; `cos` reads and
  briefs, it does not assign work.

## Numbers and status facts

A number or a status fact (revenue, collected, costs, signed, paid, open, closed) goes out only when
verified on two independent sources. `judge` is the exit gate: `/judge check` returns
`VALIDATED`, `DISCREPANT`, `NOT VERIFIED` or `NOT VERIFIABLE`. The supervisor asks the person
whether to pass numbers through the judge, per `assistant.judge` (`ask`, `always`, `off`).
`controller` verifies Org-OS goals instead: the two roles do not replace each other.
