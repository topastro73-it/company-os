# Skills — Index

Skill curate, riscritte per la struttura a zone di CompanyOS
(`company/{zona}`, `vault/`, `20-Clienti/{slug}`; config integrazioni in `config/integrations.yaml`).
Due categorie:

- **Skill operative**: comandi eseguibili e/o integrazione con sistemi esterni
- **Skill di contesto**: framework e guide lette come background per informare le decisioni

Agenti di riferimento: vedi `ARCHITECTURE.md` §6 (`ceo`, `cos`, `sales`, `delivery`, `product`, `cto`, `finance`, `compliance`, `marketing`, `admin`).

## Skill operative

| Skill | Path | Usata da | Una riga |
|-------|------|----------|----------|
| **Opportunity Management** | `os/skills/opportunity-management/SKILL.md` | Sales (owner), CoS, CEO, Finance | Modello account↔opportunità, stage HubSpot-aligned, aging, board `PIPELINE.md`, drill-down deal |
| **Partner Onboarding** | `os/skills/partner-onboarding/SKILL.md` | Delivery (owner), Sales, Product | Onboarding partner 90 giorni: fasi, milestone, scheda cliente in `20-Clienti/{slug}/` |
| **Customer Success** | `os/skills/customer-success/SKILL.md` | Delivery (owner), Sales, CEO, CoS | Health score, churn prevention, QBR ed expansion plan per cliente |
| **Outbound & ABM** | `os/skills/account-based-outreach/SKILL.md` | Sales (owner), Marketing, CEO | Campagne outbound account-based: targeting, sequenze, touchpoint value-first |
| **Business Analysis** | `os/skills/business-analysis/SKILL.md` | Product (owner), CEO, CoS | Analisi funzionale interattiva: AS-IS/TO-BE, process map, data model, gap analysis, functional spec |
| **QA & Testing** | `os/skills/qa-testing/SKILL.md` | CTO (owner), Product | Test plan, test case, test report, smoke/security test in `company/prodotto/testing/` |
| **ClickUp** | `os/skills/clickup-task-sync/SKILL.md` | Product, CTO, CoS | Sync spec/roadmap/azioni con ClickUp — sempre PREPARE → APPROVE → EXECUTE via `clickup-pending/` |
| **Ricerca nel contesto** | `os/skills/ricerca-contesto/SKILL.md` | Tutti gli agenti (skill di base) | Cerca nel RAG del repo e nelle fonti esterne in sola lettura prima di rispondere, cita i file, dichiara `RAG` nella riga finale |
| **Operating Rhythm** | `os/skills/operating-rhythm/SKILL.md` | CoS (owner), CEO, Sales, Delivery, Product | Vista della persona sul repo: la mia giornata, prep call, minuta e recap, coda approvazioni, stato account, radar del team |
| **Gmail** | `os/skills/gmail-reading/SKILL.md` | Tutti gli agenti | Email come contesto (scan, ricerca thread) — mai dati sensibili fuori zona |
| **Fatture in Cloud** | `os/skills/invoicing-sync/SKILL.md` | Finance (owner), CEO, CoS | Sync fatture emesse, aging crediti, cashflow → `vault/finance/` |
| **Qonto** | `os/skills/qonto-banking/SKILL.md` | Finance (owner), CEO, CoS | Saldi, transazioni e riconciliazione bancaria → `vault/finance/` |
| **Stripe** | `os/skills/stripe-payments/SKILL.md` | Finance (owner), CEO, Sales | Pagamenti, subscription, payout; cross-ref clienti Stripe ↔ `20-Clienti/` |
| **ERP** | `os/skills/erp-sync/SKILL.md` | Finance (owner), CEO, CoS | Pipe dati live ERP (fatturazione, cashflow, KPI) via MCP/REST |
| **Financial Import** | `os/skills/financial-export-analysis/SKILL.md` | Finance (owner), CEO, CoS | Metodologia parsing export JSON statico: formule MRR/burn/runway e regole specifiche dell'azienda |
| **Admin & Controllo** | `os/skills/admin-management-control/SKILL.md` | Finance (owner), CEO | Controllo di gestione startup italiana: cashflow, costi ricorrenti, adempimenti, incentivi |
| **Audit & Compliance** | `os/skills/audit-compliance/SKILL.md` | Compliance (owner), CTO, CEO, Sales | NIS2, GDPR, ISO27001: status, gap analysis, policy review, vendor assessment |
| **Investor Relations** | `os/skills/investor-relations/SKILL.md` | Finance (owner), CEO, Compliance | Investor update, pitch prep, data room readiness, cap table narrative |
| **Skill Creator** | `os/skills/skill-creator/SKILL.md` | Admin (owner) — richieste da tutti | Intervista conversazionale per creare nuove skill senza conoscenze tecniche |
| **Agent Creator** | `os/skills/agent-creator/SKILL.md` | Admin (owner) — richieste da tutti | Intervista conversazionale per creare nuovi agenti senza conoscenze tecniche |

## Skill di contesto

| Skill | Path | Usata da | Una riga |
|-------|------|----------|----------|
| **Pricing** | `os/skills/pricing-strategy/SKILL.md` | Product, Finance, Sales | Tiers dell'azienda, bundling, packaging, quotazioni (`20-Clienti/{slug}/proposte/quote-*`) |
| **Presentations** | `os/skills/presentations-and-reports/SKILL.md` | CEO, Finance, Marketing, Sales, Delivery | Deck con il brand kit (`brand/company-theme.js`): pitch, board, proposte — pptx come build on-demand |
| **Report PDF** | `os/skills/presentations-and-reports/report/README.md` | CEO, Sales, Delivery | Report PDF per clienti e partner con il template HTML `report/` (A4 orizzontale) |
| **Spreadsheets** | `os/skills/spreadsheet-generation/SKILL.md` | Finance, Product, Sales | Template e convenzioni per modelli finanziari e dashboard xlsx |
| **Writing** | `os/skills/business-writing/SKILL.md` | Marketing, CEO, Sales | Tone of voice, strutture, anti-slop (`references/`) per contenuti e copy |

## Regole d'uso

1. **Leggi** il `SKILL.md` della skill prima di eseguire un suo comando; carica i file di supporto solo se servono.
2. **Output nella zona giusta**: rispetta le destinazioni indicate dalla skill (zona Drive-master o `vault/`).
3. **Scritture esterne** (ClickUp, HubSpot, email, Drive publish): sempre PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`).
4. **Credenziali**: mai valori nel repo — i nomi delle variabili sono censiti in `config/integrations.yaml`.
5. **Skill interne prima dei plugin generici**: hanno il contesto dell'azienda (ICP, pricing, partner model).
