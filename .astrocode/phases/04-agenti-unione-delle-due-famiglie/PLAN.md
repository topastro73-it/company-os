# Piano — Fase 4: agenti, unione delle due famiglie

Obiettivo: `os/agents/` contiene esattamente 15 agenti (i 12 di company-os, più `hr`, `legal`,
`judge`), ognuno con `AGENT.md` e `AGENT.en.md` che portano sotto il titolo la riga di base
(`**Skill di base:** context-search, …` / `**Base skills:** context-search, …`) controllata in CI. Le
sette coppie con lo stesso ruolo sono unite secondo la tabella approvata; i comandi utili di
ceo-routine entrano in `ceo`, quelli di system-admin in `admin`, onboarding è già coperto da `admin`.
Il core porta la mappa dei rinomini degli agenti (`tools/core/RENAMES-AGENTS`) che il pull usa per
migrare le istanze; l'indice `AGENTS.md`/`.en.md` è generato e controllato. Canone vincolante:
CONTEXT.md (decisioni 1–9), CRITERIA.md (C1–C16, BASE `3b60f00`), ADR-003, ADR-006, ADR-008,
ADR-011, ADR-012, ADR-013, ADR-014. Formato del piano come la fase 3.

**La tabella delle unioni (sezione A) e le destinazioni di ceo-routine, onboarding e system-admin
(sezioni B, C) vanno approvate da Andrea prima di eseguire qualsiasi task** (decisione 1, C9, C10,
C13). Le risposte si registrano sotto "Domande per Andrea".

## Ondate

L'esecuzione è sequenziale su un solo branch; le ondate sono la vista di pianificazione. Ogni task che
tocca `os/agents/`, `os/protocols/`, `os/skills/` o `tools/core/` cambia un file del MANIFEST e lo
rigenera nello stesso commit: per questo, dopo W2, la catena è obbligata (un file, un proprietario per
ondata: `tools/core/MANIFEST`).

| Ondata | Task | Perché in quest'ordine |
|---|---|---|
| W1 | t1, t2 | infrastruttura a file disgiunti: pull con la mappa degli agenti (unico a rigenerare il MANIFEST), generatore dell'indice degli agenti (file nuovo, nessun MANIFEST) |
| W2 | t3, t4 | il controllo degli agenti riusa `parse_renames` e la mappa di t1 (solo `scripts/audit/`); la riga di base nei 12 agenti esistenti (MANIFEST dopo t1) |
| W3–W5 | t5 → t6 → t7 | i tre agenti nuovi prima delle fusioni, così `ceo`, `admin`, `compliance` e `controller` possono citarli senza rompere il link-lint |
| W6–W11 | t8 → t9 → t10 → t11 → t12 → t13 | fusioni secondo la tabella A e le sezioni B, C; catena per il MANIFEST |
| W12 | t14 | controllo degli agenti e indice bloccanti, `AGENTS.md` generato, mappa degli handoff in un protocollo, roster nei documenti e nella config d'esempio |
| W13 | t15 | changelog 0.14.0, MANIFEST alla nuova versione, gate finale su C1–C16 |

## Sezione A — tabella delle unioni e skill di base (da approvare)

K = si tiene company-os così com'è (cambiano solo la riga di base, i riferimenti rinominati e l'elenco
dei comandi). M = fusione: base company-os, dall'altra versione entrano **solo** i comandi e le regole
generiche elencati qui; ogni comando nuovo ha `.md` + `.en.md` ed è elencato nella tabella dei comandi
di `AGENT.md`/`AGENT.en.md`. Dall'altra versione non si copia mai un percorso fuori dal layout di
company-os, un blocco d'istanza o un trigger in prosa ("Come CFO, …": diventa `/finance <comando>`).
N = agente nuovo. Le skill di base sono nomi della fase 3, `context-search` sempre per prima.

| Agente | Origine | Scelta | Cosa entra dall'altra versione | Cosa si scarta e perché | Skill di base (dopo `context-search`) |
|---|---|---|---|---|---|
| `admin` | company-os | M | da system-admin: `checkpoint`, `rollback` (sezione C) | changelog: già `/admin changelog`; onboarding: già `setup` + `onboard-person` (sezione C) | agent-creator, skill-creator |
| `ceo` | ceo + ceo-routine | M | da ceo-routine: `priorities`, `pending`, `skip`, `reflect` (sezione B); riscritte le righe "non esiste più un agente HR" (rapporto esplicito con `hr`) e "assorbe le funzioni HR minime" | `start`, `close`, `update`, `process-signals` (sezione B); niente rilevamento della macchina né strati di memoria | operating-rhythm, communication-principles, analysis-frameworks |
| `compliance` | company-os | K + confine | — (il confine con `legal` si riscrive in t6: compliance = certificazioni, evidence, vendor, `contract-review`) | — | audit-compliance |
| `controller` | company-os | K + confine | — (una riga sul rapporto con `judge` in t7; `criteria` e `verify` invariati) | — | analysis-frameworks |
| `coo` | company-os | K | — | — | operating-rhythm, analysis-frameworks |
| `cos` | cos + chief-of-staff | M leggera | `decision-review` (decisioni oltre la data di revisione) | briefing, digest, meeting, follow-up, status: già `daily-briefing`, `weekly-digest`, `prepare-meeting`, `follow-up-tracker`, `status-check`; `action-plan` rimandato (vedi Rimandato) | operating-rhythm, metrics-tracking, gmail-reading |
| `cto` | cto + cto | M | `tech-debt-review` (piano di riduzione del debito tecnico) | security-audit = `security-review`; `/qa` = skill `qa-testing` | qa-testing, audit-compliance, analysis-frameworks |
| `delivery` | company-os | K | — | — | customer-success, partner-onboarding, operating-rhythm |
| `finance` | finance + cfo | M | `burn-analysis`, `scenario-analysis`, `unit-economics`, `financial-model` (skill `spreadsheet-generation`), `budget-review`, `pricing-model` (skill `pricing-strategy`) | fundraising-prep ≈ `data-room` + `investor-update`; trigger in prosa riscritti come `/finance …` | admin-management-control, investor-relations, pricing-strategy, spreadsheet-generation |
| `marketing` | marketing + marketing | M | `campaign-brief`, `seo-analysis` | write-blogpost = `write-post`; nurture-plan = `sequence` | business-writing, content-library, account-based-outreach |
| `product` | product + product-manager | M | `roadmap-review`, `competitive-analysis` (matrice di funzionalità, non messaggi né battlecard), `write-epic` | `pricing-analysis`: coperto da `/finance pricing-model` e skill `pricing-strategy` (vedi Domanda 4); comandi di business analysis restano nella skill `business-analysis`; `sprint-planning` rimandato | saas-business-strategy, business-analysis, analysis-frameworks, clickup-task-sync |
| `sales` | sales + sales | M | `pricing-quote`, `objection-handler`, `competitive-battlecard` (la cartella esiste nell'altra versione senza comando: si scrive il comando), `pipeline-review` (report narrativo datato, distinto da `board`) | gli altri comandi duplicano `opportunity`, `board`, `proposal`, `outbound`, `funnel`, `deal-review`: l'esecutore li elenca nel messaggio di commit con il comando che li copre | opportunity-management, account-based-outreach, pricing-strategy, customer-success |
| `hr` | altra famiglia | N | 6 comandi: `hiring-profile`, `onboarding-plan`, `team-review`, `compensation-benchmark`, `culture-doc`, `performance-framework` | settore fisso ("startup B2B SaaS") e percorsi dell'altro layout | communication-principles, audit-compliance |
| `legal` | altra famiglia | N | 5 comandi: `privacy-audit`, `terms-of-service`, `ip-review`, `risk-assessment`, `compliance-check` solo se non duplica `compliance` (vedi sotto) | `contract-review` resta in `compliance` (legal ci rimanda); `compliance-check` = `/compliance gap-analysis` + `status`: scartato | audit-compliance, business-writing |
| `judge` | un'istanza | N | 1 comando: `check` | strumenti, fogli, ERP e nomi di persona dell'istanza; nessuna regola nel kernel (Rimandato) | financial-export-analysis |

Nota su `legal`: con `compliance-check` scartato i comandi sono 4 (`privacy-audit`, `terms-of-service`,
`ip-review`, `risk-assessment`). Totale comandi nuovi: admin 2, ceo 4, cos 1, cto 1, finance 6,
marketing 2, product 3, sales 4, hr 6, legal 4, judge 1 = 34 (68 file `.md`/`.en.md`).

## Sezione B — i comandi di ceo-routine (8) e dove vanno

Confronto con la skill `operating-rhythm` (`my-day`, `meeting-prep`, `publish-call`, `follow-up-all`,
`approvals`, `project-pulse`, `new-project`, `record-decision`, `team-radar`) e con i comandi di `ceo`
(`start`, `close`, `decision`, `okr-review`, `quarterly-review`) e di `cos`.

| Comando di ceo-routine | Esito | Coperto da / che cosa fa di nuovo |
|---|---|---|
| `start` | scartato | `/ceo start` + `operating-rhythm my-day` |
| `close` | scartato | `/ceo close` |
| `update` (aggiornamento metriche) | scartato | skill `metrics-tracking` (+ `/cos status-check`) |
| `priorities` | **nuovo `/ceo priorities`** | le 3 priorità di oggi dai dati delle zone, in sola lettura, nessun file scritto; non è un briefing (quello è `/cos daily-briefing`) |
| `pending` | **nuovo `/ceo pending`** | cosa aspetta il CEO oltre le approvazioni (`operating-rhythm approvals`): promesse scadute o in scadenza, dati richiesti e non forniti, risposte dovute |
| `skip` | **nuovo `/ceo skip <voce>`** | segna una voce come saltata consapevolmente, massimo 3 a settimana, registrata nel file degli impegni del CEO della zona `direzione`; non cancella mai nulla |
| `reflect` | **nuovo `/ceo reflect`** | 5 domande strategiche non ovvie, ognuna ancorata a un dato delle zone citato con il percorso; nessuna decisione presa |
| `process-signals` | scartato (Domanda 1) | trasforma esportazioni di ricerche esterne in segnali: legato a uno strumento d'istanza; se generalizzato, sarebbe un comando di `cos` |

Il file della zona `direzione` oggi chiamato `ceo-routine.md` (promesse aperte del CEO) è un file di
zona, non l'agente, ma C8 vieta il token `ceo-routine` fuori dalla mappa: si rinomina in
`ceo-commitments.md` in tutti i riferimenti (Domanda 2), con nota di migrazione nel changelog.

## Sezione C — onboarding e system-admin in admin

| Parte | Esito | Coperto da / comando nuovo |
|---|---|---|
| onboarding: configurazione guidata iniziale dell'istanza (lingua, azienda, persone, strumenti, zone) | coperta | `/admin setup` (`os/agents/admin/commands/setup.md`) |
| onboarding: attivazione di una persona | coperta | `/admin onboard-person` |
| onboarding: marcatore finale "istanza inizializzata" e offerta di rivedere una sezione | rimandata (Domanda 6) | si aggiungerebbe come fase di `setup`, non come comando |
| system-admin: voce di changelog e versione | coperta | `/admin changelog` |
| system-admin: checkpoint con tag | **nuovo `/admin checkpoint`** | tag annotato `vX.Y.Z` sulla versione corrente del changelog, repo pulito, push del tag solo dopo conferma; attua la sezione "Checkpoint" di `os/protocols/changelog.md` |
| system-admin: rollback | **nuovo `/admin rollback [vX.Y.Z \| list]`** | `list` elenca i tag; con un tag ripristina **solo i file di sistema** elencati in `os/protocols/changelog.md` § Rollback con `git checkout <tag> -- <percorsi>` più un commit nuovo (mai `reset --hard`, mai riscrittura della storia); non tocca `company/`, `vault/`, `system/wiki/`, la config reale, il changelog storico; PREPARE → APPROVE → EXECUTE; voce `change` nel changelog nello stesso commit; handoff a `/admin publish`; nelle istanze avvisa che i file del core tornano alla versione del master al pull successivo |

Né `system-admin` né `onboarding` diventano cartelle in `os/agents/` o `os/skills/`.

## Scelte di progetto fissate dal piano (valgono per tutti i task)

- **Sorgenti in sola lettura.** `$SIB_AGENTS` = la cartella degli agenti del template gemello;
  `$SIB_SYSADMIN` = il `SKILL.md` di system-admin del template gemello; `$JUDGE_SRC` = l'`AGENT.md`
  del giudice di un'istanza. I percorsi assoluti li dà l'orchestratore nel brief dell'esecutore: **non
  si scrivono mai** in un file del repo né nei messaggi di commit (C14). Non si nomina il template
  gemello né l'istanza. Dall'altra versione si prende il contenuto generico, si riscrive nel layout di
  company-os (zone `company/<zona>/…`, `vault/…`, `config/…`, segnaposto `{company}`, `{cliente}`).
- **Riga di base.** In ogni `AGENT.md`: titolo H1, una riga vuota, poi
  `**Skill di base:** context-search, <skill>, …`; in `AGENT.en.md`: `**Base skills:** context-search, …`.
  Elenco separato da `, `, nomi in chiaro (niente backtick), `context-search` primo, nessun doppione,
  stesso elenco IT/EN, solo cartelle `os/skills/<n>/SKILL.md` esistenti, mai una chiave di
  `tools/core/RENAMES`. Elenchi: colonna "Skill di base" della sezione A.
- **Mappa dei rinomini degli agenti** `tools/core/RENAMES-AGENTS` (file a sé: `tools/core/RENAMES` resta
  delle skill, perché `skill-check.py --renames` ne tratta ogni riga come skill). Stessa sintassi
  (`<vecchio> <nuovo>`, commenti `#`, cumulativa, niente catene né cicli), validata dallo stesso
  `parse_renames(text, label)`. Contenuto: `chief-of-staff cos`, `cfo finance`, `product-manager product`,
  `ceo-routine ceo`. `moderator`, `onboarding`, `system-admin` non sono chiavi. Nel MANIFEST.
- **Pull con la mappa degli agenti** (`do_pull`, generalizzando il meccanismo delle skill): la mappa si
  legge dalla SORGENTE (se presente deve essere nel suo MANIFEST, altrimenti exit 2; non valida → exit 2,
  nulla scritto; assente → comportamento attuale). `plan_skill_moves` diventa una funzione per tipo
  (`skills` → `os/skills/`, `agents` → `os/agents/`), stessa regola per file: i file del vecchio MANIFEST
  seguono la logica attuale; ogni file non del core sotto `os/agents/<vecchio>/` si sposta in
  `os/agents/<nuovo>/` con lo stesso sottopercorso, byte per byte; la cartella di destinazione che esiste
  già è normale (`ceo-routine → ceo` è una fusione in una cartella esistente); se il file di destinazione
  esiste o è nel nuovo MANIFEST → avviso di collisione, il file resta dov'è, mai sovrascritto né
  cancellato; `os/local/agents/<nuovo>/` presente → avviso. Scansione dei riferimenti (segnala e non
  modifica, stessi file della scansione skill): per ogni vecchio nome di agente
  `agents/<vecchio>(?![a-z0-9-])`, lo slug `\[<vecchio>\]`, il comando `(?<![\w/-])/<vecchio>(?![\w-])`,
  e il token intero solo per i nomi con trattino. Output: sezione "Agenti rinominati" (spostamenti,
  collisioni) e riferimenti nella sezione già esistente, in stdout e `--report`. Idempotente: al secondo
  pull nella vecchia cartella restano al più i file in collisione, che producono solo l'avviso.
- **Generatore dell'indice degli agenti** `tools/core/agents-index.py` (core, così le istanze rigenerano
  il proprio indice): `python3 tools/core/agents-index.py [--root DIR] [--check]`. Legge
  `os/agents/*/AGENT.md` (+ `AGENT.en.md`) e `os/local/agents/*/AGENT.md`; un agente è marcato locale se
  sta in `os/local/agents/` o se, esistendo `tools/core/MANIFEST`, il suo `AGENT.md` non vi è elencato.
  Per ogni agente: slug (cartella), nome (titolo H1), missione (prima frase del primo paragrafo dopo il
  primo `## `, troncata a 200 caratteri), skill di base (dalla riga di base, "—" se manca), comandi
  (`commands/*.md` esclusi `.en.md`, ordinati). Scrive `os/agents/AGENTS.md` (dati da `AGENT.md`) e
  `AGENTS.en.md` (dati da `AGENT.en.md`; un agente locale senza `.en.md` usa i dati IT, marcato):
  intestazione "generato, non editare a mano" con il comando, tabella ordinata per slug, poi una sezione
  fissa "Come si invoca un agente" (il testo attuale, generico) e un rimando a
  `os/protocols/agent-handoffs.md` per la mappa degli handoff. Un `AGENT.md` illeggibile o senza H1 non
  fa fallire il generatore (riga con "—"). Output deterministico. `--check` → exit 1 nominando il file.
  Indici in `CORE_EXCLUDE` (già).
- **Controllo degli agenti** `scripts/audit/agent-check.py` (guardrail del template, selftest in
  `scripts/audit/tests/test_agent_check.py`):
  `python3 scripts/audit/agent-check.py [--root DIR] [--base | --renames] [--agent NOME ...]`; senza
  opzioni fa tutto. Base (ogni cartella di `os/agents/`): `AGENT.md` e `AGENT.en.md` presenti; prima riga
  non vuota dopo l'H1 nel formato fissato; `context-search` primo; nessun doppione; ogni nome è
  `os/skills/<n>/SKILL.md` esistente; nessun nome è chiave di `tools/core/RENAMES` (rifiutato anche se
  mappato); elenco IT == EN. Rinomini: `RENAMES-AGENTS` valida (`parse_renames` di `sync.py` via
  `importlib`), nessuna chiave è cartella di `os/agents/`, ogni valore lo è; su `git ls-files` meno
  `tools/core/RENAMES-AGENTS`, `system/CHANGELOG*.md`, `system/wiki/`, `.astrocode/`: nessun
  `agents/<vecchio>([/`'") ]|$)`, nessuno slug `` `[<vecchio>]``, nessun `/<vecchio> `, e per i nomi con
  trattino nessuna occorrenza a confine di parola come `git grep -w`. Ogni errore nomina agente o
  file:riga; exit 1 se ce n'è almeno uno. Bloccante in `audit.yml` da t14.
- **Agenti nuovi.** Struttura delle sezioni come gli agenti di company-os (Identità e missione,
  Persone servite, Contesto da caricare, Comandi, Guardrail, Handoff; EN con gli stessi titoli degli
  `.en.md` esistenti). Output per zona, mai per percorso assoluto; scritture esterne via
  `os/protocols/external-writes.md`; dati 🔴 solo in `vault/`. `hr`: organizzazione, cultura, profili di
  assunzione nella zona `direzione`; dati retributivi 🔴 in `vault/hr/`; `config/people.yaml` e ACL
  restano a `ceo`/`admin` (hr propone, `/admin onboard-person` attiva gli accessi); evidence di
  formazione e policy verso la zona `compliance`. `legal`: contratti commerciali, privacy, proprietà
  intellettuale, termini di servizio, rischio legale; output nella zona `compliance` (cartella
  `legal/`), contratti firmati 🔴 in `vault/`; non dà interpretazioni legali vincolanti senza un
  professionista; `contract-review` resta a `compliance`. `judge`: un numero o un fatto di stato esce
  solo se verificato su due fonti indipendenti; gerarchia generica delle fonti (primarie = banca,
  fatturazione, contratti firmati; registri = ERP o fogli; note = zone e wiki), dichiarate in
  `config/integrations.yaml`; esiti `VALIDATO` / `DISCORDANTE` / `NON VERIFICATO` / `NON VERIFICABILE`
  (EN `VALIDATED` / `DISCREPANT` / `NOT VERIFIED` / `NOT VERIFIABLE`); fonte mancante o divergente → il
  dato non esce, o esce marcato; sezione "Cosa non fai"; rapporto con `controller`: judge è il cancello
  d'uscita dei numeri e dei fatti di stato, non verifica i goal dell'Org-OS né scrive criteri.
- **Parole che restano.** Il formulario settoriale già presente negli agenti di company-os (finance: SRL
  italiana, bandi, nomi italiani dei comandi; product/delivery/marketing: B2B2B, PMI) è fuori fase,
  salvo dove una fusione tocca la stessa riga; ciò che questa fase scrive è generico (C14). Debito
  registrato a fine fase (Rimandato).
- **MANIFEST verde a ogni commit.** Ogni task che cambia un file del core chiude con
  `python3 tools/core/sync.py --update-manifest` alla versione corrente **0.13.0** e `--check` verde. I
  file nuovi sotto una radice del core sono un avviso finché una rigenerazione non li include. Solo t15
  aggiunge la voce di changelog 0.14.0 e cambia versione.
- **Regole di commit per ogni task.** Ogni `.md` nuovo o modificato e il suo `.en.md` nello stesso
  commit. Prima di committare si eseguono i passi bloccanti di `audit.yml`:
  `bash scripts/audit/secret-scan.sh`, `python3 scripts/audit/link-lint.py --strict`,
  `python3 scripts/audit/ledger-check.py`, `python3 -m unittest discover -s scripts/audit/tests`,
  `python3 scripts/audit/convention-check.py --strict`, `python3 scripts/audit/i18n-parity.py --strict`,
  `python3 scripts/audit/skill-check.py`, `python3 tools/core/skills-index.py --check`,
  `python3 tools/core/sync.py --check`, più `agent-check.py` nella forma del momento (`--base --agent
  <toccati>` fino a t13, tutto da t14). Repo pubblico (C14): nessun nome d'istanza, d'azienda, di
  cliente, di persona, del template gemello, di strumenti privati; nessun `/Users/`, `/home/`,
  `C:\Users`, `~/.claude`; nessun id reale (`[A-Za-z0-9_-]{28,}`); email solo `example.com`. Nessuna
  nuova esenzione in `i18n-parity-allow.txt` o `link-lint-allow.txt` per percorsi sotto `os/agents/`
  (C1). Commit in inglese `<categoria>: <sintesi>`; solo t15 porta `(0.14.0)`.

## Task

### t1 — Il pull legge la mappa dei rinomini degli agenti: sposta, segnala, è idempotente
- **id:** t1
- **files:** `tools/core/sync.py` `tools/core/RENAMES-AGENTS` `scripts/audit/tests/test_core_sync.py` `os/protocols/sync.md` `os/protocols/sync.en.md` `tools/core/MANIFEST`
- **depends_on:** —
- **criteri:** C5, C6, C16
- **test-first.** In `test_core_sync.py` una classe nuova con due master finti, nomi sintetici (mai quelli
  della mappa reale): v1 con `os/agents/alfa/AGENT.md`; v2 con `os/agents/alfa/AGENT.md`,
  `os/agents/beta/AGENT.md` e `tools/core/RENAMES-AGENTS` = `vecchio-agente alfa`, `vecchio beta`. Casi:
  istanza con file locali `os/agents/vecchio-agente/AGENT.md` (collide con quello del core) e
  `os/agents/vecchio-agente/commands/locale.md`, `os/agents/vecchio/commands/x.md`,
  `os/agents/estraneo/AGENT.md` (fuori mappa), `CLAUDE.md` e `os/local/regole.md` che citano
  `os/agents/vecchio-agente/AGENT.md`, `` `[vecchio]` ``, `/vecchio `, `vecchio-agente`. `--dry-run` →
  elenca gli spostamenti, hash di tutti i file identici prima/dopo; pull → `locale.md` e `x.md` sotto
  `alfa/commands/` e `beta/commands/` con lo stesso sha256, il vecchio `AGENT.md` resta con avviso di
  collisione e non sovrascrive quello del core (`cmp`), `estraneo/` intatto, i quattro riferimenti
  elencati in stdout e nel `--report` con file e vecchio nome e sha256 invariati, `vecchio-agente-extra`
  non segnalato, `--check` exit 0; secondo pull → nessun file aggiunto, aggiornato, spostato o rimosso,
  `changed=false`; `os/local/agents/alfa/` → avviso; mappa non valida (catena, vecchio ripetuto, slug con
  maiuscole) o fuori dal MANIFEST della sorgente → exit 2, nulla scritto; sorgente senza
  `RENAMES-AGENTS` → comportamento attuale; i test delle skill rinominate restano verdi. Poi
  l'implementazione secondo le scelte fissate (costante `RENAMES_AGENTS_REL`, pianificazione per tipo,
  pattern dei riferimenti degli agenti, potatura delle cartelle vuote anche sotto `os/agents/`,
  docstring), `tools/core/RENAMES-AGENTS` con intestazione di commento (formato, regola cumulativa,
  ADR-014) e le quattro coppie; in `os/protocols/sync.md`/`.en.md` sezione "Agenti rinominati" (cosa
  sposta, collisioni, cosa segnala, cosa non tocca). Chiudere con `--update-manifest` (0.13.0).

### t2 — Generatore dell'indice degli agenti
- **id:** t2
- **files:** `tools/core/agents-index.py` `scripts/audit/tests/test_agents_index.py`
- **depends_on:** —
- **criteri:** C7, C16
- **test-first.** Radice finta con due agenti del core (uno con comandi, `AGENT.en.md` con missione
  inglese, riga di base) in `tools/core/MANIFEST`, un agente in `os/agents/` non nel MANIFEST e uno in
  `os/local/agents/`: il generatore scrive i due indici con ogni agente una volta, dati IT nel `.md` e EN
  nel `.en.md`, i due locali marcati, la riga "—" per un agente senza riga di base; due esecuzioni →
  file identici; `--check` exit 0 subito dopo, exit 1 (con il nome del file) dopo aver cambiato la
  missione, la riga di base o aggiunto un agente; un `AGENT.md` senza H1 non fa fallire. Poi lo script
  secondo le scelte fissate. Gli indici del repo non si toccano qui (generati in t14). File nuovo sotto
  `tools/core/`: avviso di `--check`, MANIFEST invariato.

### t3 — Guardrail agent-check: riga di base, mappa degli agenti, vecchi nomi
- **id:** t3
- **files:** `scripts/audit/agent-check.py` `scripts/audit/tests/test_agent_check.py`
- **depends_on:** t1
- **criteri:** C3, C4, C5, C8, C16
- **test-first.** Fixture in repo git temporanei con due skill (`context-search`, `alfa-skill`),
  `tools/core/RENAMES` con `vecchia-skill alfa-skill`, `tools/core/RENAMES-AGENTS` con
  `vecchio-agente ag` e un agente `ag` valido: repo pulito → exit 0. Ogni corruzione → exit 1 e l'output
  nomina l'agente o il file: riga di base assente in `AGENT.md` (C4a); senza `context-search` (C4b);
  `nonexistent-skill` in `AGENT.en.md` (C4c); `context-search` sostituito da `vecchia-skill` (C4d,
  rifiutato anche se mappato); agente nuovo con titolo e nessuna riga (C4e); `context-search` non primo;
  doppione; riga non subito sotto il titolo; elenco IT ≠ EN; `AGENT.en.md` mancante; mappa con chiave
  esistente come cartella, valore inesistente, catena; file tracciato che cita `agents/vecchio-agente/`,
  `` `[vecchio-agente]` `` o il token `vecchio-agente`; le stesse citazioni in `RENAMES-AGENTS`,
  `system/CHANGELOG.md`, `system/wiki/`, `.astrocode/` → ignorate; `--agent` limita il controllo di
  base; `--renames` salta la base. Poi lo script secondo le scelte fissate. Non ancora in `audit.yml`
  (entra in t14).

### t4 — Riga di base nei 12 agenti di company-os
- **id:** t4
- **files:** `os/agents/{admin,ceo,compliance,controller,coo,cos,cto,delivery,finance,marketing,product,sales}/AGENT.md` e `AGENT.en.md` `tools/core/MANIFEST`
- **depends_on:** t1
- **criteri:** C3, C15
- **test-after** (il controllo è `agent-check.py`, testato in t3). Solo l'inserimento della riga di base
  (colonna "Skill di base" della sezione A) tra titolo e prima sezione, con una riga vuota prima e dopo;
  nient'altro cambia. Gate: per ognuno dei 12 la prima riga non vuota dopo l'H1 ha il formato fissato
  (controllo a mano o `agent-check.py --base --agent <a>` se t3 è già sul branch). Chiudere con
  `--update-manifest` (0.13.0; entra anche `agents-index.py` se t2 è già sul branch).

### t5 — Agente hr, nuovo e completo IT/EN
- **id:** t5
- **files:** `os/agents/hr/` (`AGENT.md`, `AGENT.en.md`, `commands/{hiring-profile,onboarding-plan,team-review,compensation-benchmark,culture-doc,performance-framework}.md` + `.en.md`) `tools/core/MANIFEST`
- **depends_on:** t3, t4
- **criteri:** C1, C3, C12, C14
- **test-after.** Da `$SIB_AGENTS/hr` in sola lettura, riscritto secondo "Agenti nuovi": settore fisso
  rimosso, percorsi nelle zone, confini scritti (`ceo` approva ruoli e `config/people.yaml`, `admin
  onboard-person` attiva gli accessi, `compliance` riceve le evidence), `compensation-benchmark` legge e
  scrive solo in `vault/hr/` (🔴), mai stipendi nominativi fuori dal vault. Riga di base
  `context-search, communication-principles, audit-compliance`. `AGENT.en.md` e ogni comando `.en.md`
  scritti in inglese. Gate: `agent-check.py --base --agent hr`, greps di C14 su `os/agents/hr/`,
  link-lint, i18n-parity. Chiudere con `--update-manifest` (0.13.0).

### t6 — Agente legal nuovo e confine con compliance
- **id:** t6
- **files:** `os/agents/legal/` (`AGENT.md`, `AGENT.en.md`, `commands/{privacy-audit,terms-of-service,ip-review,risk-assessment}.md` + `.en.md`) `os/agents/compliance/AGENT.md` `os/agents/compliance/AGENT.en.md` `tools/core/MANIFEST`
- **depends_on:** t5
- **criteri:** C1, C3, C12, C13, C14
- **test-after.** Da `$SIB_AGENTS/legal` in sola lettura, riscritto secondo "Agenti nuovi"; nessun
  `contract-review` né `compliance-check` in legal (sezione A): legal rimanda a
  `/compliance contract-review` per la revisione dei contratti. In `compliance/AGENT.md`/`.en.md`: la
  missione "Compliance & Legal" diventa compliance = certificazioni, policy, evidence, vendor,
  `contract-review`; legal = contratti commerciali, privacy, IP, termini di servizio, con handoff nei
  due sensi; i comandi di compliance non cambiano. Invii esterni via `external-writes.md`. Gate:
  `agent-check.py --base --agent legal --agent compliance`, greps di C14, link-lint, i18n-parity.
  Chiudere con `--update-manifest` (0.13.0).

### t7 — Agente judge nuovo e confine con controller
- **id:** t7
- **files:** `os/agents/judge/` (`AGENT.md`, `AGENT.en.md`, `commands/check.md`, `commands/check.en.md`) `os/agents/controller/AGENT.md` `os/agents/controller/AGENT.en.md` `tools/core/MANIFEST`
- **depends_on:** t6
- **criteri:** C1, C3, C11, C14
- **test-after.** Da `$JUDGE_SRC` in sola lettura, riscritto secondo "Agenti nuovi": tolti strumenti,
  ERP, fogli e nomi di persona dell'istanza; regola delle due fonti nel corpo (non solo nel titolo);
  esiti e "Cosa non fai". `/judge check [file|testo]`: solo in chat, tabella voce → fonte 1 → fonte 2 →
  esito, nessun file scritto. In `controller/AGENT.md`/`.en.md` una riga nel ruolo o negli handoff:
  judge è il cancello d'uscita dei numeri e dei fatti di stato, controller verifica i goal dell'Org-OS;
  `criteria` e `verify` invariati. Gate: `agent-check.py --base --agent judge --agent controller`,
  greps di C14, link-lint, i18n-parity. Chiudere con `--update-manifest` (0.13.0).

### t7b — Il kernel chiede di usare il judge quando si parla di numeri
- **id:** t7b
- **files:** `os/kernel/core.md` `os/kernel/core.en.md` `tools/hooks/supervisor.sh` `config/company.example.yaml` `scripts/audit/tests/test_supervisor_hook.py` `scripts/audit/tests/test_kernel_rules.py` `scripts/audit/tests/test_assistant_config.py` `tools/core/MANIFEST`
- **depends_on:** t7
- **criteri:** C11, C17
- **test-first.** Nuova sottosezione "Numeri e fatti di stato" nella sezione "Comportamento dell'assistente"
  del kernel (IT/EN): quando un messaggio della persona o la risposta contiene numeri o fatti di stato
  (fatturato, incassato, firmato, pagato, aperto, chiuso, saldi, scadenze), l'assistente chiede alla
  persona se far verificare i numeri al `judge` (`/judge check`) prima di darli per buoni; la domanda è
  breve, una volta per risposta, e non blocca. Comportamento in `config/company.yaml → assistant.judge`:
  `ask` (default: chiede), `always` (passa sempre dal judge senza chiedere), `off` (non chiede);
  documentato in `config/company.example.yaml`. Il gancio legge `assistant.judge` (default `ask`, valore
  fuori lista → `ask`) e stampa la riga solo se non è `off`. Il promemoria del gancio (`supervisor.sh`, IT/EN) aggiunge una
  riga generica con la stessa regola; il gancio resta exit 0, niente rete. Test: il kernel IT/EN contiene
  la regola e i tre valori; il gancio la stampa in IT e in EN con `ask`/`always` e la omette con `off`;
  la config d'esempio ha `judge: ask`. Chiudere con `--update-manifest` (0.13.0).

### t8 — ceo assorbe ceo-routine; file degli impegni rinominato
- **id:** t8
- **files:** `os/agents/ceo/AGENT.md` `os/agents/ceo/AGENT.en.md` `os/agents/ceo/commands/{priorities,pending,skip,reflect}.md` + `.en.md` `os/agents/ceo/commands/start.md` `os/agents/ceo/commands/start.en.md` `os/agents/ceo/commands/quarterly-review.md` `os/agents/ceo/commands/quarterly-review.en.md` `os/agents/cos/commands/follow-up-tracker.md` `os/agents/cos/commands/follow-up-tracker.en.md` `tools/core/MANIFEST`
- **depends_on:** t7
- **criteri:** C8, C9, C12, C13, C14
- **test-after.** I quattro comandi della sezione B, da `$SIB_AGENTS/ceo-routine` in sola lettura,
  ognuno con una riga che dice cosa non fa (rimando a `operating-rhythm`, `/ceo start`, `/cos …`);
  `skip` scrive in `direzione/ceo-commitments.md`. Il file di zona `ceo-routine.md` diventa
  `ceo-commitments.md` in ceo `AGENT`, `start` e cos `follow-up-tracker` (IT/EN). In `AGENT.md`/`.en.md`:
  tabella dei comandi con i quattro nuovi; la frase sulle funzioni HR diventa un rapporto esplicito
  (`hr` prepara profili, piani e review; `ceo` decide ruoli e approva i cambi di `config/people.yaml`;
  `admin onboard-person` attiva gli accessi). In `quarterly-review` "funnel ISP" → "funnel di segmento"
  (IT/EN). Gate: `git grep -nw ceo-routine -- os/` vuoto, `agent-check.py --base --agent ceo --agent cos`,
  greps di C14, link-lint, i18n-parity. Chiudere con `--update-manifest` (0.13.0).

### t9 — cos (decision-review) e product (fusione)
- **id:** t9
- **files:** `os/agents/cos/AGENT.md` `os/agents/cos/AGENT.en.md` `os/agents/cos/commands/decision-review.md` + `.en.md` `os/agents/product/AGENT.md` `os/agents/product/AGENT.en.md` `os/agents/product/commands/{roadmap-review,competitive-analysis,write-epic}.md` + `.en.md` `tools/core/MANIFEST`
- **depends_on:** t8
- **criteri:** C1, C13, C14
- **test-after.** Righe `cos` e `product` della sezione A, da `$SIB_AGENTS/chief-of-staff` e
  `$SIB_AGENTS/product-manager` in sola lettura. `decision-review` legge le decisioni della zona
  `direzione` (`os/protocols/decisions.md`) oltre la data di revisione e propone a `/ceo decision`,
  senza modificarle. `competitive-analysis` = matrice di funzionalità, con handoff a
  `/marketing competitor-messaging` e `/sales competitive-battlecard` (quest'ultimo arriva in t11: il
  riferimento si scrive come comando in backtick, non come percorso, per non rompere il link-lint).
  Tabelle dei comandi aggiornate. Gate: `agent-check.py --base --agent cos --agent product`, greps di
  C14, link-lint, i18n-parity. Chiudere con `--update-manifest` (0.13.0).

### t10 — cto e marketing (fusioni)
- **id:** t10
- **files:** `os/agents/cto/AGENT.md` `os/agents/cto/AGENT.en.md` `os/agents/cto/commands/tech-debt-review.md` + `.en.md` `os/agents/marketing/AGENT.md` `os/agents/marketing/AGENT.en.md` `os/agents/marketing/commands/{campaign-brief,seo-analysis}.md` + `.en.md` `tools/core/MANIFEST`
- **depends_on:** t9
- **criteri:** C1, C13, C14
- **test-after.** Righe `cto` e `marketing` della sezione A, da `$SIB_AGENTS/cto` e `$SIB_AGENTS/marketing`
  in sola lettura; tabelle dei comandi aggiornate; nessun altro cambiamento. Gate come t9 per i due
  agenti. Chiudere con `--update-manifest` (0.13.0).

### t11 — sales (fusione)
- **id:** t11
- **files:** `os/agents/sales/AGENT.md` `os/agents/sales/AGENT.en.md` `os/agents/sales/commands/{pricing-quote,objection-handler,competitive-battlecard,pipeline-review}.md` + `.en.md` `tools/core/MANIFEST`
- **depends_on:** t10
- **criteri:** C1, C13, C14
- **test-after.** Riga `sales` della sezione A, da `$SIB_AGENTS/sales` in sola lettura. `pricing-quote`
  usa il listino ufficiale (skill `pricing-strategy`, `vault/finance/`) e manda a `ceo` sconti e deal
  sopra soglia come oggi; `pipeline-review` scrive un report datato nella zona `commerciale`, distinto
  dalla vista di `board`. Il messaggio di commit elenca i comandi scartati con il comando che li copre.
  Gate come t9. Chiudere con `--update-manifest` (0.13.0).

### t12 — finance (fusione)
- **id:** t12
- **files:** `os/agents/finance/AGENT.md` `os/agents/finance/AGENT.en.md` `os/agents/finance/commands/{burn-analysis,scenario-analysis,unit-economics,financial-model,budget-review,pricing-model}.md` + `.en.md` `tools/core/MANIFEST`
- **depends_on:** t11
- **criteri:** C1, C13, C14
- **test-after.** Riga `finance` della sezione A, da `$SIB_AGENTS/cfo` in sola lettura. Ogni comando dice
  in una riga in cosa differisce da `cashflow` / `data-room` / `investor-update`; dati 🔴 solo da
  `vault/finance/`; `pricing-model` è il modello economico del prezzo (margini, ricavi), il listino resta
  della skill `pricing-strategy`. Il formulario settoriale già presente in `finance/AGENT.md` resta
  (fuori fase) salvo le righe toccate. Gate come t9. Chiudere con `--update-manifest` (0.13.0).

### t13 — admin: checkpoint e rollback
- **id:** t13
- **files:** `os/agents/admin/AGENT.md` `os/agents/admin/AGENT.en.md` `os/agents/admin/commands/{checkpoint,rollback}.md` + `.en.md` `tools/core/MANIFEST`
- **depends_on:** t12
- **criteri:** C1, C10, C13, C14
- **test-after.** Sezione C, da `$SIB_SYSADMIN` in sola lettura, nel modello di company-os: entrambi i
  comandi attuano `os/protocols/changelog.md` (§ Checkpoint, § Rollback) senza ripeterne le regole;
  PREPARE → APPROVE → EXECUTE per push del tag e commit di rollback; `rollback` usa solo
  `git checkout <tag> -- <percorsi di sistema>` + commit nuovo, mai `reset --hard` o force-push. Tabella
  dei comandi di admin con le due righe nuove; nessun cambiamento a `setup`, `onboard-person`, `health`.
  Gate: `agent-check.py --base --agent admin`, greps di C14, link-lint, i18n-parity, e `ls
  os/agents/*/ -d | wc -l` = 15. Chiudere con `--update-manifest` (0.13.0).

### t14 — Controllo e indice bloccanti; AGENTS.md generato; roster nei documenti
- **id:** t14
- **files:** `.github/workflows/audit.yml` `.github/workflows/core-sync.yml` `os/agents/AGENTS.md` `os/agents/AGENTS.en.md` `os/protocols/agent-handoffs.md` `os/protocols/agent-handoffs.en.md` `os/protocols/README.md` `os/protocols/README.en.md` `ARCHITECTURE.md` `ARCHITECTURE.en.md` `config/people.example.yaml` `scripts/audit/convention-check.py` `os/skills/agent-creator/SKILL.md` `os/skills/agent-creator/SKILL.en.md` `os/skills/skill-creator/SKILL.md` `os/skills/skill-creator/SKILL.en.md` `tools/core/MANIFEST`
- **depends_on:** t2, t13
- **criteri:** C2, C4, C7, C8, C12, C16
- **test-after.** In `audit.yml` due passi bloccanti nuovi, "Agent check (blocca su riga di base, skill
  inesistenti, mappa degli agenti e vecchi nomi)" con `python3 scripts/audit/agent-check.py` e "Indice
  degli agenti (blocca se non rigenerato)" con `python3 tools/core/agents-index.py --check`; commento di
  testa aggiornato. In `core-sync.yml`, accanto all'indice delle skill, "Rigenera l'indice degli agenti"
  (`python3 tools/core/agents-index.py --root .` se il file esiste). La mappa degli handoff e le regole
  trasversali dell'attuale `AGENTS.md` passano in `os/protocols/agent-handoffs.md`/`.en.md` con le
  righe per `hr`, `legal`, `judge`; riga nuova nel README dei protocolli IT/EN. Indici generati con
  `python3 tools/core/agents-index.py` (15 agenti). `ARCHITECTURE.md`/`.en.md` § Agenti: righe per
  `hr`, `legal`, `judge`, compliance senza "legal", ceo senza HR. `config/people.example.yaml`: elenco
  degli agenti di default con `hr`, `legal`, `judge`. `convention-check.py`: l'esempio `` `[cfo]` `` nel
  docstring diventa uno slug inventato non della mappa. agent-creator e skill-creator (secondo la
  Domanda 7): il passo "aggiorna `AGENTS.md`" diventa "rigenera con `python3 tools/core/agents-index.py`"
  e il modello di agente porta la riga di base. Gate: tutti i passi bloccanti, compreso
  `agent-check.py` completo; prove di forza in una copia temporanea annotate nel riepilogo: C4 a–e →
  il passo esce ≠ 0 nominando agente o file; missione o riga di base cambiata, o agente valido aggiunto,
  senza rigenerare → `agents-index.py --check` ≠ 0, dopo la rigenerazione 0; C2: `[hr]`, `[legal]`,
  `[judge]` accettati, `[cfo]`, `[chief-of-staff]`, `[moderator]` rifiutati; C8: i due `git grep` del
  criterio vuoti. Chiudere con `--update-manifest` (0.13.0).

### t15 — Changelog 0.14.0 e MANIFEST alla nuova versione (gate finale)
- **id:** t15
- **files:** `system/CHANGELOG.md` `system/CHANGELOG.en.md` `tools/core/MANIFEST`
- **depends_on:** t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12, t13, t14
- **criteri:** C1–C16 (gate di tutti), in particolare C5, C6, C14, C15, C16
- **test-after.** Voce in cima `## [0.14.0] — feat: …` IT ed EN con righe `feat(agents)` (unione delle
  sette coppie secondo la tabella, hr, legal, judge, comandi di ceo-routine in ceo, checkpoint e rollback
  in admin), `feat(core)` (mappa dei rinomini degli agenti nel pull, generatore dell'indice),
  `feat(audit)` (agent-check e indice bloccanti), `change(agents)` (riga di base, confini
  compliance/legal e controller/judge, file `ceo-commitments.md`), `change(protocols)` (mappa degli
  handoff), più la nota di migrazione per le istanze: il pull sposta i comandi locali sotto i vecchi nomi
  degli agenti e segnala collisioni e riferimenti da sistemare a mano; rinominare nella zona `direzione`
  il file `ceo-routine.md` in `ceo-commitments.md`; rigenerare `os/agents/AGENTS.md` con
  `python3 tools/core/agents-index.py` e aggiornare la propria copia di `core-sync.yml`; gli agenti
  locali vanno in `os/local/agents/`; aggiornare `default_agent` in `config/people.yaml` per chi usava
  un vecchio nome. Le voci vecchie non si riscrivono. Ultimo passo:
  `python3 tools/core/sync.py --update-manifest` (0.14.0). Gate annotati nel riepilogo: tutti i passi
  bloccanti di `audit.yml`; C1 (15 cartelle, gemelli `.en.md`, nessuna esenzione nuova); C5 (contenuto
  della mappa, sha256 nel MANIFEST, `RENAMES` delle skill intatta); C6 da capo a fondo (`git archive
  3b60f00` in `OLD`, istanza finta, pull da `OLD`, cartelle locali sotto i vecchi nomi e `moderator`,
  `--dry-run` poi pull reale con `--report`, `cmp`, sha256, `--check`, secondo pull vuoto); C7
  nell'istanza (indice con `moderator`, pull successivo che non lo sovrascrive); C14 (greps del criterio
  su `os/agents/`, `RENAMES-AGENTS`, voce di changelog); C16 prove di forza (pull che ignora la mappa
  degli agenti, controllo che accetta una riga senza `context-search` → almeno un test fallisce).
  Commit `feat: one set of agents for both families, base skills and agent rename map (0.14.0)`.

## Rimandato (non sono task)

- `/cos action-plan`, `/product sprint-planning`: opzionali nella ricerca, non richiesti da un criterio.
- `/ceo process-signals` (Domanda 1).
- Marcatore "istanza inizializzata" in `/admin setup` (Domanda 6).
- Formulario settoriale già presente negli agenti di company-os (finance: SRL italiana, bandi, nomi
  italiani dei comandi, strumenti specifici; product/delivery/marketing: B2B2B, PMI; ceo: resto del
  lessico di settore): da registrare come debito a fine fase.
- Charter in `os/org/roles/` e voci in `os/org/services.yaml` per `hr`, `legal`, `judge`.
- `moderator`, la cartella `_shared/` e la migrazione effettiva delle istanze (fuori fase).

## Domande per Andrea

> Risposte (Andrea, 2026-12-04): tutte confermate come raccomandato, tabella A compresa, tranne il giudice: oltre a `/judge check`, il kernel chiede all'utente di usare il judge ogni volta che un messaggio parla di numeri o fatti di stato (task t7b). Andrea ha scritto "6" ma il contenuto ("ogni volta che parlo di numeri mi chiedi di usare il judge") riguarda la domanda 5; la 6 resta come consigliata.

> Risposte: da registrare qui prima dell'esecuzione, insieme all'approvazione delle sezioni A, B e C.

1. **`process-signals` di ceo-routine.** Trasforma le esportazioni di uno strumento di ricerca esterno
   in segnali: è legato a uno strumento d'istanza. Consiglio: scartarlo; se serve, un comando generico
   di `cos` in una fase successiva.
2. **Il file di zona `direzione/ceo-routine.md`.** C8 vieta il token `ceo-routine` fuori dalla mappa,
   quindi il file delle promesse del CEO va rinominato. Consiglio: `ceo-commitments.md`, con nota di
   migrazione (le istanze lo rinominano nella zona; il pull segnala i riferimenti).
3. **Confine legal/compliance.** Consiglio: compliance = certificazioni, policy, evidence, vendor e
   `contract-review`; legal = privacy, proprietà intellettuale, termini di servizio, rischio legale, e
   rimanda a `/compliance contract-review`; `compliance-check` di legal scartato perché coincide con
   `/compliance gap-analysis`.
4. **Tre comandi sul prezzo.** `product pricing-analysis`, `finance pricing-model`, `sales pricing-quote`
   si sovrapporrebbero. Consiglio: tenere `finance pricing-model` (modello economico) e `sales
   pricing-quote` (preventivo dal listino), scartare `product pricing-analysis` (product passa a finance).
5. **Giudice.** Consiglio: sì al comando `/judge check [file|testo]` (solo chat, tabella voce → fonti →
   esito); no per ora a una regola del kernel che faccia passare ogni numero dal giudice (va pesata a
   parte, è un cambio di comportamento per tutte le istanze).
6. **Marcatore finale di onboarding.** L'altra versione chiude il setup con un marcatore
   "inizializzato" e l'offerta di rivedere una sezione. Consiglio: rimandarlo; `/admin setup` copre già
   il percorso e C10 chiede solo che nulla sparisca senza destinazione.
7. **agent-creator e skill-creator.** Il contenuto delle skill è fuori fase, ma oggi agent-creator dice
   di aggiornare a mano `AGENTS.md` e crea agenti senza riga di base, che la CI ora blocca. Consiglio:
   sì a una correzione minima (rigenerare l'indice con lo script, riga di base nel modello).
8. **Formulario settoriale già presente.** Finance (SRL italiana, bandi, comandi in italiano),
   product/delivery/marketing (B2B2B, PMI). Consiglio: lasciarlo fuori da questa fase e registrarlo come
   debito; qui si neutralizza solo ciò che una fusione tocca (es. "funnel ISP" in `quarterly-review`).
