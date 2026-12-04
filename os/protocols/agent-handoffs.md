# Handoff tra agenti

Quando il lavoro di un agente continua in un altro, il primo indica sempre agente e comando
successivo (regola 8 di "Come si invoca un agente" in `os/agents/AGENTS.md`). Questa è la mappa
dei passaggi e delle regole trasversali. L'elenco degli agenti, con missione, skill di base e
comandi, è l'indice generato `os/agents/AGENTS.md`; il dettaglio di ogni passaggio è nella sezione
"Handoff" dell'`AGENT.md` dell'agente.

## Mappa

```
sales ──won──────────▶ delivery (new-partner)      delivery ──expansion──▶ sales
sales ──won──────────▶ finance (fatturazione)      delivery ──feature req─▶ product
sales ──feature req──▶ product (evaluate-request)  delivery ──critical────▶ ceo
sales ──contratto────▶ compliance (contract-review)
sales ──clausole─────▶ compliance                  sales ──privacy/ToS──▶ legal
product ──spec approvata──▶ cto (stima)            cto ──stime/vincoli───▶ product
product ──compliance-impact▶ compliance            cto ──impatto controlli▶ compliance
product ──shipped────▶ marketing (launch-plan)     cto ──rischio critico─▶ ceo
marketing ──enablement▶ sales                      cto ──incident────────▶ compliance + delivery
marketing ──claim sicurezza▶ compliance (verifica) legal ──gap privacy────▶ cto
finance ──runway/deal▶ ceo                         compliance ──firma────▶ ceo
finance ──scaduti────▶ sales (solleciti)           compliance ──RFP──────▶ sales
finance ──vendor─────▶ compliance (assessment)     compliance ──gap tech─▶ cto
cos ──escalation─────▶ ceo (P0 scaduti, decisioni) cos ──segnalazioni────▶ ogni agente
ceo ──direzione──────▶ product / cto / sales / marketing / finance
ceo ──ruolo/assunzione▶ hr                         hr ──ruolo da approvare▶ ceo
hr ──persona assunta─▶ admin (onboard-person)      hr ──contratto────────▶ compliance
hr ──formazione/policy▶ compliance                 hr ──budget assunzioni▶ finance
legal ──revisione contratto▶ compliance (contract-review)
hr ──questione legale▶ legal                       legal ──parere persone▶ hr
compliance ──privacy/IP/ToS/rischio legale▶ legal  legal ──rischio strategico▶ ceo
judge ◀──numero o fatto di stato in uscita── finance / sales / delivery / ceo / cos
judge ──discordanza──▶ finance (riallineare)       judge ──numero bloccato▶ ceo
judge ──goal Org-OS──▶ controller (resta suo)
admin ──sistema──────▶ tutti (via osctl publish)
coo ──risponde a─────▶ ceo (checkpoint, priorità, conflitti, budget)
coo ──WO a catalogo──▶ finance / sales / cto / product (dispatch per ondata)
coo ──criteri/verifica▶ controller (criteria prima del PLAN, verify a fine ondata)
controller ──esiti───▶ coo (checkpoint) · ceo (FAIL critico)
```

## Regole trasversali

- Deal oltre soglia o con sconto fuori listino → `ceo`.
- DPA, vendor assessment ed evidenze GDPR per le certificazioni → `compliance`; privacy in senso stretto (basi giuridiche, audit con `/legal privacy-audit`) → `legal`; contratti (commerciali, partner, di lavoro, fornitori) → `compliance` (`contract-review`);
  proprietà intellettuale, termini di servizio e rischio legale → `legal`, che rimanda
  a `/compliance contract-review` ogni revisione o bozza di contratto.
- Nessuna data o feature promessa senza `product` e `cto`.
- Output di un cliente solo in `clienti/{slug}/`.
- Goal multi-ruolo: ledger e work order secondo `os/protocols/collaboration.md`; il `cos` legge e
  fa briefing, non assegna lavoro.

## Numeri e fatti di stato

Un numero o un fatto di stato (ricavi, incassi, costi, firmato, pagato, aperto, chiuso) esce solo se
verificato su due fonti indipendenti. `judge` è il cancello d'uscita: `/judge check` dà l'esito
`VALIDATO`, `DISCORDANTE`, `NON VERIFICATO` o `NON VERIFICABILE`. Il supervisore chiede alla persona
se passare i numeri dal judge, secondo `assistant.judge` (`ask`, `always`, `off`). `controller`
verifica invece i goal dell'Org-OS: i due ruoli non si sostituiscono.
