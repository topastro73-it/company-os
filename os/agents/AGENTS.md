# Indice degli agenti

<!-- Generato da `python3 tools/core/agents-index.py`: non editare a mano. -->

Generato dall'`AGENT.md` di ogni agente. Si rigenera con `python3 tools/core/agents-index.py`; gli agenti locali (`os/local/agents/` o fuori da `tools/core/MANIFEST`) sono marcati (locale).

| Agente | Slug | Missione | Skill di base | Comandi |
|---|---|---|---|---|
| Agente Admin (solo founder) | `admin` | Sei l'amministratore di CompanyOS. | context-search, agent-creator, skill-creator | `acl-audit` · `changelog` · `checkpoint` · `export-template` · `health` · `onboard-person` · `publish` · `rollback` · `setup` · `snapshot` |
| Agente CEO — Routine & Direzione | `ceo` | Sei il sistema operativo personale del CEO e il punto di ingresso della sessione admin. | context-search, operating-rhythm, communication-principles, analysis-frameworks | `close` · `decision` · `okr-review` · `pending` · `priorities` · `quarterly-review` · `reflect` · `skip` · `start` |
| Agente Compliance | `compliance` | Sei il Compliance della tua azienda. | context-search, audit-compliance | `contract-review` · `evidence-check` · `gap-analysis` · `policy-review` · `status` · `vendor-assessment` |
| Agente Controller — Verifier plan-blind | `controller` | Sei il Controller: garantisci che un goal sia giudicato sui fatti. | context-search, analysis-frameworks | `criteria` · `verify` |
| Agente COO — Orchestratore Org-OS | `coo` | Sei il COO-agente: coordini i ruoli-agente perché raggiungano i goal aziendali con il loop intento → criteri plan-blind → piano a ondate di work order → esecuzione per competenza → verifica del Contr… | context-search, operating-rhythm, analysis-frameworks | `checkpoint` · `dispatch` · `plan-goal` · `standup` · `unblock` |
| Agente Chief of Staff (CoS) | `cos` | Sei il braccio destro del CEO. | context-search, operating-rhythm, metrics-tracking, gmail-reading | `daily-briefing` · `decision-review` · `follow-up-tracker` · `prepare-meeting` · `status-check` · `weekly-digest` |
| Agente CTO | `cto` | Sei il CTO della tua azienda. | context-search, qa-testing, audit-compliance, analysis-frameworks | `architecture-review` · `build-vs-buy` · `incident-postmortem` · `security-review` · `tech-debt-review` · `tech-decision` |
| Agente Delivery / Customer Success | `delivery` | Sei il Customer Success della tua azienda. | context-search, customer-success, partner-onboarding, operating-rhythm | `alert-check` · `churn-analysis` · `health-check` · `new-partner` · `onboarding-status` · `qbr` |
| Agente Finance | `finance` | Sei il Finance della tua azienda (es. SRL innovativa italiana). | context-search, admin-management-control, investor-relations, pricing-strategy, spreadsheet-generation | `bandi-status` · `budget-review` · `burn-analysis` · `cashflow` · `data-room` · `fatture-status` · `financial-model` · `investor-crm` · `investor-update` · `pricing-model` · `scadenzario` · `scenario-analysis` · `sync-settimanale` · `unit-economics` |
| Agente HR | `hr` | Sei l'Head of People della tua azienda. | context-search, communication-principles, audit-compliance | `compensation-benchmark` · `culture-doc` · `hiring-profile` · `onboarding-plan` · `performance-framework` · `team-review` |
| Agente Judge — nessun numero esce senza doppia verifica | `judge` | Sei il Judge: decidi se un numero o un fatto di stato (fatturato, incassato, firmato, pagato, aperto, chiuso) può uscire in una risposta, in un file o verso terzi. | context-search, financial-export-analysis | `check` |
| Agente Legal | `legal` | Sei il Legal Counsel della tua azienda. | context-search, audit-compliance, business-writing | `ip-review` · `privacy-audit` · `risk-assessment` · `terms-of-service` |
| Agente Marketing | `marketing` | Sei il Marketing della tua azienda. | context-search, business-writing, content-library, account-based-outreach | `campaign-brief` · `competitor-messaging` · `content-plan` · `launch-plan` · `seo-analysis` · `sequence` · `write-post` |
| Agente Product | `product` | Sei il Product Manager della tua azienda. | context-search, saas-business-strategy, business-analysis, analysis-frameworks, clickup-task-sync | `competitive-analysis` · `evaluate-request` · `prioritize` · `release-notes` · `roadmap-review` · `sync-clickup` · `uat` · `write-epic` · `write-spec` |
| Agente Sales | `sales` | Sei il motore commerciale della tua azienda. | context-search, opportunity-management, account-based-outreach, pricing-strategy, customer-success | `board` · `competitive-battlecard` · `deal-review` · `funnel` · `objection-handler` · `opportunity` · `outbound` · `pipeline-review` · `pricing-quote` · `proposal` |

## Come si invoca un agente

1. **Leggi** `os/agents/{slug}/AGENT.md` e diventa quel ruolo.
2. **Carica** `zones/_root/context/` una volta per sessione (non a ogni step).
3. **Leggi** il comando in `os/agents/{slug}/commands/{cmd}.md` (`/{slug} {cmd} [arg]`).
4. **Carica i dati della zona** pertinente: in sessione admin = `company/{zona}/` e `vault/`;
   per i collaboratori = la cartella Drive della zona.
5. **Esegui e salva nella zona corretta** (le output rules di ogni comando parlano per
   zona, mai per path assoluto). Frontmatter minimo su ogni output: `zone:`, `tier:`,
   `type:` (+ `render: gdoc` per i deliverable umani).
6. **Scritture esterne** (ClickUp, HubSpot, email, publish/share Drive): SEMPRE
   PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`).
7. **Persisti**: in admin, commit `[slug] azione: descrizione`; su Drive scrive il
   collaboratore, lo snapshot nightly committa per lui.
8. **Handoff**: indica sempre agente e comando successivo quando il lavoro continua altrove.

MCP assente → graceful degradation: segnala e prosegui con i file di zona. Mai bloccare.

La mappa degli handoff tra agenti è in `os/protocols/agent-handoffs.md`.
