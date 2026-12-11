# Changelog — CompanyOS

Ogni modifica ai file di sistema (`os/`, `zones/`, `config/`, `CLAUDE.md`, `tools/`) richiede
una entry qui nello stesso commit. Categorie: `feat` / `change` / `fix` / `breaking` / `refactor`.
Semver. Dopo il merge di una modifica di sistema → `osctl publish` per distribuirla su Drive.

## [0.14.3] — change: la ricerca nel contesto cerca ovunque prima di chiedere un fatto

- change(skills): `context-search` (IT/EN) estende il passo 1 e la risposta. Se la domanda riguarda un fatto della persona con cui si lavora (link, nome, numero, data, dove sta un file, chi è una persona, cosa si è deciso) e il RAG non lo trova, si fa un grep su tutti i repo vicini del portfolio, comprese le parti che copie e snapshot non portano, poi le fonti esterne. Un comando che fallisce o esce vuoto per un errore non vale come "non c'è". Si chiede solo dopo, e la domanda dice dove si è cercato; vale anche per i dati mancanti a metà lavoro. Nasce da un caso reale: un link chiesto all'utente che compariva centinaia di volte nel marketing di un repo vicino. Le istanze lo ricevono con il prossimo pull del core.

## [0.14.2] — fix: il RAG tratta come 🔴 solo `local/` alla radice, `os/local/` si indicizza

- fix(rag): il pattern fisso di `tools/rag/profile.py` marcava 🔴 ogni cartella `local/` a qualunque profondità, quindi `os/local/` (varianti d'istanza: regole e agenti, non dati riservati) restava fuori dall'indice di ogni istanza e il profilo non poteva rimediare. Ora `local/` è 🔴 (e sempre escluso) solo alla radice del repo, dove vive lo scratch personale gitignorato; `vault/` resta 🔴 a qualunque profondità. Docstring di `profile.py` e `privacy.py` e README del RAG aggiornati; nuovi test per `os/local/`.

## [0.14.1] — fix: allineamenti di agenti, zona compliance e strumenti del core

- fix(agents): `legal` non tratta più i dati personali come 🔴 (regola 2 del kernel): 🔴 è solo l'elenco del kernel in `vault/`, `40-Finance/` e `70-Contratti-Riservati/`; i dati personali seguono le regole normali di privacy. La voce 0.14.0 dice il modello finale una sola volta.
- fix(zones): `zones/compliance/CLAUDE.md` elenca la cartella `legal/` (scritta dall'agente `legal`) e non dice più che il CEO scrive lì nel ruolo legal.
- fix(hooks): il parser di ripiego di `supervisor.sh` legge `supervisor`, `language` e `judge` solo come figli diretti di `assistant:`, non chiavi annidate (per esempio `assistant.models.supervisor`).
- fix(core): il pull ripristina il bit eseguibile dei file eseguibili anche a contenuto invariato e non stampa più l'intestazione degli agenti rinominati quando non ci sono spostamenti.
- fix(skills): `SKILLS.en.md` rimanda a `SKILL.en.md` di ogni skill (l'indice IT resta su `SKILL.md`); `link-skills.py` non collega una skill il cui `name` nel frontmatter differisce dalla cartella (avviso, exit 0; con `--check` exit 1).
- fix(osctl): `export-template` non usa i segnaposto di `company.example.yaml` come termini vietati quando manca `config/company.yaml`.

## [0.14.0] — feat: un solo insieme di agenti per le due famiglie, skill di base e mappa dei rinomini

- feat(agents): `os/agents/` ha 15 agenti, ognuno con `AGENT.md` e `AGENT.en.md`. Le sette coppie con lo
  stesso ruolo sono unite per confronto (si tiene la versione di company-os e si aggiungono solo comandi
  generici mancanti): `ceo` assorbe i comandi utili del coach operativo (`pending`, `priorities`,
  `reflect`, `skip`), `cos` guadagna `decision-review`, `product` `roadmap-review`,
  `competitive-analysis` e `write-epic`, `cto` `tech-debt-review`, `marketing` `campaign-brief` e
  `seo-analysis`, `sales` `pricing-quote`, `objection-handler`, `competitive-battlecard` e
  `pipeline-review`, `finance` `burn-analysis`, `scenario-analysis`, `unit-economics`,
  `financial-model`, `budget-review` e `pricing-model`, `admin` `checkpoint` e `rollback`. Entrano tre
  agenti nuovi: `hr` (organizzazione, cultura, profili di assunzione; i compensi restano 🔴 in
  `vault/`), `legal` (privacy, proprietà intellettuale, termini di servizio, rischio legale) e `judge`
  (un numero o un fatto di stato esce solo se verificato su due fonti indipendenti, comando
  `/judge check`).
- feat(kernel): quando un messaggio o una risposta tocca numeri o fatti di stato, il supervisore chiede
  alla persona se passarli da `/judge check`; la domanda non blocca. Opzione `assistant.judge`
  (`ask` di default, `always`, `off`) in `config/company.yaml`; il gancio `tools/hooks/supervisor.sh`
  lo ricorda in italiano e in inglese.
- feat(core): `tools/core/RENAMES-AGENTS` è la mappa vecchio nome → nuovo nome degli agenti
  (`chief-of-staff` → `cos`, `cfo` → `finance`, `product-manager` → `product`, `ceo-routine` → `ceo`).
  Il pull la legge dalla sorgente e sposta in `os/agents/<nuovo>/` i file non del core rimasti sotto il
  vecchio nome (mai sovrascritti né cancellati; una collisione è segnalata), segnala senza modificarli i
  riferimenti locali ai vecchi nomi (`--report` compreso) ed è idempotente; `--dry-run` elenca gli
  spostamenti senza scrivere. `tools/core/agents-index.py` genera `os/agents/AGENTS.md` e
  `AGENTS.en.md` dagli `AGENT.md`; gli indici restano fuori dal MANIFEST e nelle istanze elencano
  anche gli agenti locali.
- feat(audit): `scripts/audit/agent-check.py` è bloccante: ogni agente ha la riga di base, con
  `context-search` per prima, solo skill esistenti e lo stesso elenco in IT e in EN; nessun
  riferimento ai vecchi nomi degli agenti. Anche l'indice degli agenti è controllato in CI
  (`agents-index.py --check`).
- change(agents): ogni `AGENT.md` porta sotto il titolo `**Skill di base:** context-search, …`
  (EN `**Base skills:** …`). Confini scritti tra `compliance` (certificazioni, policy, evidence,
  `contract-review`) e `legal`, e tra `controller` (goal dell'Org-OS) e `judge` (cancello d'uscita
  dei numeri). Il file di zona dei promemoria e delle promesse del CEO si chiama
  `ceo-commitments.md` (prima `ceo-routine.md`). Onboarding e system-admin non diventano agenti né
  skill: le parti utili sono comandi di `admin`.
- change(protocols): la mappa degli handoff e le regole trasversali passano da `os/agents/AGENTS.md` a
  `os/protocols/agent-handoffs.md`, con le righe di `hr`, `legal` e `judge`; `agent-creator` rigenera
  l'indice con lo script e il suo modello porta la riga di base.
- fix(audit): `convention-check.py` salta `.astrocode/phases/`, dove i documenti di fase citano di
  proposito slug fuori roster come controesempi (già nel codice, annotato qui); il roster degli slug di
  commit comprende `hr`, `legal` e `judge`.
- Migrazione per le istanze: 1) il pull notturno usa già il `sync.py` scaricato; un pull a mano va fatto
  col `sync.py` nuovo, altrimenti i file locali restano sotto i vecchi nomi; 2) il pull sposta i
  comandi locali sotto `chief-of-staff`, `cfo`, `product-manager` e `ceo-routine` nelle cartelle `cos`,
  `finance`, `product` e `ceo`, e segnala collisioni (per esempio un `AGENT.md` locale) e riferimenti ai
  vecchi nomi da correggere a mano (`CLAUDE.md`, `os/local/`, `default_agent` in `config/people.yaml`);
  3) rinomina nella zona `direzione` il file `ceo-routine.md` in `ceo-commitments.md`; 4) rigenera
  `os/agents/AGENTS.md` con `python3 tools/core/agents-index.py` (il pull notturno lo fa da solo) e
  aggiorna la tua copia di `core-sync.yml` (indice degli agenti); 5) gli agenti locali, come `moderator`,
  vanno in `os/local/agents/` (o restano dove sono: l'indice li elenca come locali); 6) aggiungi
  `assistant.judge` in `config/company.yaml` se vuoi `always` o `off`; senza la chiave vale `ask`.
- fix(agents): il confine tra `compliance` e `legal` è senza giri: `compliance` possiede i contratti (commerciali, partner, di lavoro, fornitori) con `contract-review`, `legal` privacy, proprietà intellettuale, termini di servizio e rischio legale. `/ceo pending` non elenca più le decisioni proposte: sono in `operating-rhythm` `approvals`.
- fix(agents): `legal` non assegna più a `hr` esiti su contratti (sono di `compliance`) ma pareri su questioni di persone; la privacy è divisa: `compliance` tiene DPA, vendor assessment ed evidenze GDPR per le certificazioni, `legal` basi giuridiche e audit privacy. Regola 2 del kernel: i dati 🔴 stanno solo in `vault/` (contratti firmati in `vault/contratti/{slug}/`), `40-Finance/` e `70-Contratti-Riservati/`; `20-Clienti/{slug}/contratti/` ha solo un README puntatore. I dati personali non sono 🔴: seguono le regole normali di privacy (mai PII in wiki, learnings, commit message e briefing), anche per `legal`.
- fix(agents): i contratti firmati 🔴 non stanno più nella cartella contratti del cliente ma solo in `vault/`, `40-Finance/` e `70-Contratti-Riservati/`; onboarding e offboarding di persone (formazione sulla sicurezza, revoca accessi) restano solo di `hr`; il GDPR in `gap-analysis` è solo framework di certificazione, l'audit privacy è `/legal privacy-audit`; aggiunti i passaggi `hr`↔`legal` e `sales`→`legal`. fix(audit): `secret-scan` ammette i file 🔴 solo sotto `vault/`.
- fix(core): l'indice degli agenti non tronca più la missione alle abbreviazioni (`es.`, `e.g.`, `i.e.`, `ecc.`, `etc.`); `/admin rollback` elenca in PREPARE i file di sistema aggiunti dopo il tag e li rimuove con `git rm` (con approvazione) nello stesso commit, senza mai `reset --hard`.

## [0.13.0] — feat: una versione unica di ogni skill, frontmatter bilingue e nomi inglesi

- feat(skills): `os/skills/` ha una sola versione di ognuna delle 32 skill. Le 22 skill comuni ai due
  template sono nella versione scelta (o fusa, con le aggiunte in `references/`); entrano 8 skill
  generiche con il gemello `.en.md`: `analysis-frameworks`, `saas-business-strategy`,
  `communication-principles`, `content-library`, `metrics-tracking`, `naming-strategist`,
  `notebooklm-research`, `publish-to-drive`. Ogni skill ha il frontmatter `name` (uguale alla
  cartella), `description` con testo intero in italiano e in inglese entro 1024 caratteri, e `ambito`
  da una lista chiusa di otto valori. Tutte le skill hanno un nome inglese esplicativo.
- feat(core): `tools/core/RENAMES` è la mappa vecchio nome → nuovo nome. Il pull la legge dalla
  sorgente, sposta in `os/skills/<nuovo>/` i file non del core rimasti nella vecchia cartella (mai
  sovrascritti né cancellati), segnala senza modificarli i riferimenti locali ai vecchi nomi
  (`--report` compreso) ed è idempotente; `--dry-run` elenca gli spostamenti senza scrivere.
  `tools/core/skills-index.py` genera `os/skills/SKILLS.md` e `SKILLS.en.md` dal frontmatter; gli
  indici restano fuori dal MANIFEST e nelle istanze elencano anche le skill locali.
- feat(hooks): `tools/hooks/link-skills.py` collega ogni skill di `os/skills/` e `os/local/skills/` in
  `.claude/skills/`, così Claude Code le carica (link relativi, copia dove i link non si possono
  creare, mai voci non sue). `link-hook.py` registra anche un gancio `SessionStart` che lo lancia;
  `/admin setup` ha il passo corrispondente.
- feat(audit): `scripts/audit/skill-check.py` è bloccante su frontmatter, ambito, lunghezza e lingue
  della description, file interni citati o orfani, vecchi nomi e mappa; l'indice delle skill è
  controllato in CI (`skills-index.py --check`).
- change(kernel): la skill di base del kernel, del gancio e della config d'esempio si chiama
  `context-search` (prima `ricerca-contesto`).
- Migrazione per le istanze: 1) il pull notturno usa già il `sync.py` scaricato; un pull a mano va
  fatto col `sync.py` nuovo, altrimenti i file locali restano nelle vecchie cartelle; la mappa
  sposta le cartelle e il pull elenca i file locali che citano i vecchi nomi: correggili a mano;
  2) rilancia `python3 tools/hooks/link-hook.py` (gancio `SessionStart`) e
  `python3 tools/hooks/link-skills.py`; 3) aggiungi `.claude/skills/` al `.gitignore` dell'istanza;
  4) aggiorna la tua copia di `core-sync.yml` (controllo delle skill e indice); 5) rigenera l'indice
  con `python3 tools/core/skills-index.py`; il pull notturno lo rigenera da solo; 6) i sistemi esterni
  al repo che chiamano la skill di base con il vecchio nome vanno allineati al nuovo.
- fix(audit): `skill-check.py` controlla la lingua di ogni parte della description contando le parole funzione non ambigue (almeno 3 e più di quelle dell'altra lingua), non più una parola qualsiasi.
- fix(skills): `business-writing/references/stop-slop.md` è riscritto in italiano (prima era in inglese).

## [0.12.0] — feat: sei regole di portfolio nel kernel

- feat(kernel): `os/kernel/core.md` (e `core.en.md`) ha la nuova sezione "Comportamento
  dell'assistente": supervisore a ogni messaggio (`assistant.supervisor`, default `ceo`) senza
  eccezioni, l'eccezione "le domande pure hanno risposta diretta" non esiste più; almeno una skill
  attiva (`ricerca-contesto` di base); ricerca nel contesto prima di rispondere; voce `normal` o
  `compact` (`assistant.voice`); modelli per compito (`assistant.models`); dichiarazione di ruolo
  `: mondo-ruolo <slug>` con `assistant.role_marker`; astro-code quando è installato; riga di
  trasparenza `Model · Agents · Skills · Context · RAG · Style` più `assistant.transparency.extra_fields`.
  Le regole 1–11 restano con la loro numerazione.
- feat(hooks): `tools/hooks/supervisor.sh` ricorda a ogni messaggio supervisore, skill e riga finale
  leggendo `config/company.yaml`; senza config usa i default, esce sempre 0, non blocca e non usa la
  rete. `tools/hooks/link-hook.py` lo registra come `UserPromptSubmit` in `.claude/settings.json`
  senza duplicarlo né toccare il resto.
- feat(skills): nuova skill di base `ricerca-contesto` (RAG del repo, poi `assistant.context_sources`
  in sola lettura, citazione dei file, dichiarazione nella riga finale).
- feat(config): `config/company.example.yaml` documenta la sezione `assistant:`.
- feat(admin): `/admin setup` collega il gancio (nuova Fase 4b) e lo verifica in Fase 5.
- feat(core): `tools/hooks/` è una radice del core: il pull distribuisce il gancio e l'helper,
  `--check` li verifica e il bit di esecuzione del gancio viene ripristinato.
- Migrazione per le istanze: 1) aggiorna prima `tools/core/sync.py` (un `sync.py` vecchio rifiuta le
  voci sotto `tools/hooks/`; il workflow notturno usa già quello scaricato); 2) tira il core;
  3) lancia `python3 tools/hooks/link-hook.py`; 4) aggiungi la sezione `assistant:` a
  `config/company.yaml` (per esempio `voice: compact` per chi vuole la voce compatta); 5) togli dal
  `CLAUDE.md` d'istanza le regole ora nel kernel e l'eccezione delle domande pure.
- fix(hooks): `supervisor.sh` legge `config/company.yaml` con PyYAML quando è installato (anche nel user-site) e, senza, con un parser di ripiego che capisce commenti, valori tra apici e blocchi `>-`/`|`.

## [0.11.0] — feat: distribuzione del core da company-os

- feat(core): company-os è l'unico master del core: agenti, skill, protocolli, regole comuni del kernel
  e modulo RAG. Un solo `tools/core/MANIFEST` (righe `sha256  percorso` e `# version`), con una sola
  versione, quella di questo changelog. `tools/core/sync.py` tira il core con `--from` (cartella o URL
  `.tar.gz`), verifica con `--check` (exit 1 se un file del core è modificato o manca, e sul master se
  la versione del MANIFEST non è l'ultima di questo changelog) e rigenera il MANIFEST con
  `--update-manifest`, permesso solo al master. L'opzione `--to` è tolta: il sync verso una cartella
  non esiste più. Protocollo in `os/protocols/sync.md`.
- feat(rag): il modulo RAG vive in `tools/rag/` (con i wrapper `rag-index.py`, `rag-embed.py`,
  `rag-search.py`, `rag-refresh.py`) ed è parte del core; company-os è il suo master, senza `VERSION`
  e `sync` propri. Il profilo dei pattern resta d'istanza in `config/rag-profile.json`; l'indice
  `system/rag/` è ignorato da git.
- change(kernel): le regole comuni del kernel stanno in `os/kernel/core.md` (e `core.en.md`). Le
  varianti d'istanza vanno in `os/local/`, che il sync non legge e non scrive mai. `.gitignore`:
  `local/` diventa `/local/`.
- change(admin): `/admin export-template` non esporta più il core (agenti, skill, protocolli, kernel
  comune, RAG): l'istanza nuova lo riceve con il sync. `/admin setup` indica il primo pull del core.
- feat(ci): `.github/workflows/core-sync.yml` gira ogni notte e a mano, tira il core, apre o aggiorna
  la PR "core vX.Y.Z" dal branch `core-sync`, richiama `audit.yml` e unisce solo se è verde.
  `audit.yml` è richiamabile e ha il passo bloccante `python3 tools/core/sync.py --check`.
- Migrazione per le istanze esistenti:
  1. Sposta in `os/local/` le varianti proprie oggi dentro `os/agents/`, `os/skills/`, `os/protocols/`.
  2. Copia dal template `.github/workflows/core-sync.yml` e lo step `--check` di `audit.yml`: i
     workflow non arrivano col sync.
  3. Nelle impostazioni del repo attiva "Allow GitHub Actions to create and approve pull requests".
  4. `.gitignore`: sostituisci `local/` con `/local/` e aggiungi `system/rag/`.
  5. Prima esecuzione: `python3 <clone>/tools/core/sync.py --root . --from <clone>`, poi
     `python3 tools/core/sync.py --check`.
  6. Dopo la prima PR del sync rimuovi a mano i vecchi percorsi del RAG: `scripts/rag/`,
     `scripts/rag-*.py`, i `tools/rag/rag-*.py` di layout diverso e il `MANIFEST` e il `VERSION` del
     modulo. Il sync non cancella ciò che non conosce.
  7. L'istanza che oggi è master del RAG imposta `"master": false` in `config/rag-profile.json`: il
     master è company-os e il workflow si ferma se trova `"master": true`.
- fix(core): `.gitattributes` marca i binari come `binary` (il sync non li normalizza più, l'sha torna col MANIFEST); l'export non porta mai file del core, anche se l'istanza non ha ancora il MANIFEST; tolti i nomi d'istanza dalle righe di allineamento.

## [0.10.0] — feat: pianificazione con astro-code e roadmap del core comune

- feat(system): il repo adotta [astro-code](https://github.com/uublive/astro-code) per pianificare il
  lavoro sul template. Lo stato vive in `.astrocode/` (progetto, convenzioni, decisioni, roadmap);
  i numeri di milestone, fasi e decisioni si prendono dal registro sul branch `astro-registry`.
- feat(system): milestone "Core comune del template (DEC-040)" con quattro fasi da discutere e
  pianificare: distribuzione del core (meccanismo del modulo RAG esteso ad agenti, skill, protocolli
  e regole del kernel, con company-os come master), sei regole di portfolio nel kernel, versione
  unica delle skill, unione delle famiglie di agenti.
- change(kernel): `CLAUDE.md` e `CLAUDE.en.md` hanno una sezione astro-code; nuovo `AGENTS.md`;
  `.gitignore` esclude `.claude/worktrees/`.

## [0.9.1] — change: modello di embedding predefinito bge-m3

- change(admin): `/admin setup` Fase 0b (locale/ibrido) suggerisce `ollama pull bge-m3` al posto di
  `nomic-embed-text`, che resta l'alternativa leggera per chi lavora solo in inglese. Motivo:
  `nomic-embed-text` è solo inglese e sulle note in italiano dà risultati poco pertinenti; `bge-m3` è
  multilingue e più veloce a costruire l'indice (~1,2 GB contro ~274 MB, vettori da 1024 dimensioni).
- change(config): `config/company.example.yaml → llm.embedding_model`, commento aggiornato.

## [0.9.0] — feat: intervista iniziale — LLM locale, cloud o ibrido

- feat(admin): `/admin setup` Fase 0b — subito dopo la lingua, prima di generare altri file, chiede
  *"Vuoi usare un LLM locale (es. Ollama) per i contenuti riservati e la ricerca?"*. **Locale**:
  macchina e RAM, Ollama, percorso dei modelli (anche disco esterno), modello di embedding; 🔴 solo in
  locale. **Cloud**: niente domande su Ollama, ricerca a parole chiave, file 🔴 esclusi da ricerca e
  prompt (detto in chiaro). **Ibrido** (consigliato se la macchina regge): cloud per il lavoro
  normale, locale solo per 🔴 ed embedding. Le fasi 1, 3 e 6 leggono la scelta.
- feat(config): `config/company.example.yaml → llm` (`mode`, `search`, `restricted`, campi Ollama).
  `search: semantic` registra la scelta: la ricerca semantica è in arrivo, oggi resta quella a parole
  chiave. `.env.example → OLLAMA_MODELS`.
- docs: `CLAUDE.md` §11, `bootstrap/README.md` (IT/EN).

## [0.8.0] — feat: skill Operating Rhythm, trascrizioni da URL, dry-run di publish fedele

- feat(skills): `os/skills/operating-rhythm/` — la vista della persona sul repo, in nove comandi:
  `my-day`, `meeting-prep`, `publish-call`, `follow-up-all`, `approvals`, `project-pulse`,
  `new-project`, `record-decision`, `team-radar`. Le fonti sono i file delle zone (persone,
  account, opportunità, progetti `P-NNN`, minute `type: minuta`, decisioni, file `*-pending/`) più
  ClickUp, Calendar e Gmail. `publish-call` scrive la minuta e aggiorna opportunità e scheda; le
  scritture esterne restano PREPARE → APPROVE → EXECUTE. Complementare ai comandi `/cos`.
- feat(skills): ogni comando sui meeting cerca **sempre** tra le trascrizioni, con filtro di
  pertinenza (fonti condivise con altre aziende), controllo già-importato e nessun contenuto dei
  meeting esclusi nel repo.
- feat(config): `config/integrations.example.yaml → meeting_transcripts` — le fonti delle
  trascrizioni sono URL configurabili (`sources[]`: `url`, `provider` clickup | drive | url dedotto
  dall'host, `label`, `title_format`, `shared`) più `include_terms`/`exclude_terms`.
- fix(osctl): `osctl publish --dry-run` interroga Drive in sola lettura e riporta solo ciò che un run
  vero caricherebbe (prima listava tutto il seed `company/`); senza chiave degrada a "da
  verificare". Nuovo `--only PATH` (alias `--path`, ripetibile) per pubblicare solo file o cartelle
  scelti. Test in `scripts/audit/tests/test_publish.py`.
- docs(protocols): `language.md` §2 — la regola delle varianti `.en.md` vale solo per i file di sistema.
- Allineamento: kernel dell'istanza upstream 2.11.0 ↔ company-os 0.8.0.

## [0.7.0] — feat: template report PDF (A4 orizzontale)

- feat(presentations): `os/skills/presentations/report/` — template HTML per report e documenti
  destinati a clienti e partner (PoC, QBR, assessment): copertina e 14 pagine d'esempio, una per
  componente (titoli d'azione, card, exhibit, tabelle con pill di stato, timeline, KPI, next steps),
  più `render.sh` che genera il PDF con Chrome headless e le anteprime PNG.
- Il brand è separato dal markup: colori in `assets/brand.css` (valori neutri d'esempio), loghi in
  `assets/logo-ink.png` / `logo-white.png` (segnaposto "YOUR LOGO"). La sezione "Brand" del README
  spiega come adattarlo.
- Indice `os/skills/SKILLS.md` e skill presentations aggiornati.
- Allineamento: kernel dell'istanza upstream 2.10.2 ↔ company-os 0.7.0.

## [0.6.0] — feat: Org-OS, export meccanico, allineamento al kernel 2.10.0

Prima versione derivata con `osctl export-template` invece che a mano: il template riprende tutto
quello che l'istanza sorgente ha costruito da agosto a oggi ed è generico.

- feat(org-os): agenti in squadra sui goal. Nuovi agenti `coo` (orchestratore: piano a ondate di
  work order, dispatch, standup, sblocco, checkpoint; risponde al CEO) e `controller` (verifier
  plan-blind: criteri falsificabili prima del piano, verifica sulle fonti). Charter dei ruoli in
  `os/org/roles/`, catalogo servizi `os/org/services.yaml`, diritti di decisione
  `os/org/decision-rights.yaml`, protocolli `os/protocols/collaboration.md` (ledger, work order,
  stati, escalation, anti-loop) e `os/protocols/autonomy.md` (livelli L0–L3: l'AI arriva al
  massimo a `verified`, la chiusura richiede una firma umana). Il ledger vive nella zona
  `direzione` (`ops/`). `/ceo start` fa lo standup COO sui goal attivi.
- feat(audit): `scripts/audit/ledger-check.py` — il ledger Org-OS senza cifre, IBAN, P.IVA/CF o
  contenuto 🔴, con formato valido, WO risolvibili, instradamento 🔴 solo verso chi ha ACL, firme
  umane e budget anti-loop. Bloccante in pre-commit (`--staged`) e in CI, con 97 selftest e un
  ledger finto in `scripts/audit/fixtures/ledger/`.
- feat(osctl): `osctl export-template` — deriva un template pubblico da un'istanza
  (`config/export.example.yaml`). Merge e non sovrascrittura: le `.en.md` restano, le righe marcate
  `@instance` si tolgono, leak-scan su azienda, persone, email e clienti presi dalla config, elenco
  delle traduzioni da fare. Dry-run di default, mai commit né push. Selftest in CI.
- feat(osctl): retry con backoff sugli errori transitori di Drive; `publish` include `os/skills` e
  salta `node_modules`.
- feat(kernel): regola del frontmatter (`status`, `area`, `waiting_on`) in `CLAUDE.md` e `Home.md`,
  cruscotto Obsidian Bases che ne ricava le viste.
- feat(config): `company.example.yaml → positioning.segments`: i segmenti citati da sales e
  opportunità ora hanno una chiave dove dichiararli (prima i file rimandavano a una chiave che
  l'esempio non aveva). `integrations.example.yaml → banca.external_accounts` per i conti non
  coperti dall'API della banca.
- fix(skills): la skill Qonto documenta i limiti reali dell'API (conti Open Banking esclusi,
  User-Agent rifiutato da Cloudflare con errore 1010).
- fix(audit): `system-health.py` controlla anche ledger e hook pre-commit; il grace period sui
  contatori dei learning dopo una migrazione.
- change(i18n): fixture dei selftest in `i18n-parity-allow.txt` (dati di prova, non documentazione).
- fix(privacy): tolta dal changelog 0.4.0 la descrizione del verticale dell'istanza sorgente.
- Allineamento: kernel dell'istanza upstream 2.10.0 ↔ company-os 0.6.0.

## [0.5.0] — feat: licenza MIT, intervista di setup, script d'esempio riutilizzabili

Il template prometteva un'intervista iniziale in cinque documenti e non la implementava in
nessuno: chi clonava si sentiva chiedere la lingua e poi veniva lasciato solo. Era il difetto più
grave per un sistema che vive del primo avvio.

- feat(legal): aggiunta `LICENSE` **MIT**. Senza, il default è *all rights reserved*: nessuno poteva
  legalmente riusare il template che il README invita a riusare.
- feat(agents): `os/agents/admin/commands/setup.md` (+ `.en.md`) — l'intervista iniziale, scritta per
  chi **non è tecnico**. Sei fasi con regole di conduzione vincolanti: una domanda alla volta,
  "non lo so" sempre offerto come risposta valida, nessun gergo senza traduzione immediata,
  scrittura progressiva (un setup interrotto riprende, non ricomincia), mai un secret dettato in
  chat. La Fase 3 scansiona lo stack per categoria (conto, fatturazione/ERP, pagamenti, CRM, task,
  email, documenti, compliance) e per ognuna **propone ciò che il template già porta** invece di
  lasciare il campo aperto. La Fase 4, l'unica davvero tecnica, offre l'uscita: guida passo passo
  oppure istruzioni da girare a chi gestisce l'IT.
- feat(scripts): nuova cartella `scripts/integrations/` con i primi due esempi **funzionanti**,
  `bank-qonto.sh` e `bank_qonto_sync.py` (saldi e movimenti, **sola lettura**, zero dipendenze).
  Non sono scheletri: è codice in uso in un'installazione reale, ripulito. Header scritto per chi
  non programma. Nome dell'account Keychain configurabile, funziona anche fuori da macOS via
  variabili d'ambiente. Le coordinate bancarie non vengono più lette né stampate.
- fix(skills): `os/skills/qonto/` conteneva **tre affermazioni false**: puntava a script inesistenti,
  dichiarava una dipendenza `pip install requests` che non serve, e documentava un sottocomando
  `reconcile` che lo script non ha mai implementato. Corrette tutte e tre, più i 6 file comando.
- fix(agents): `os/agents/AGENTS.md` non elencava `onboard-person`, che esiste ed è documentato nel
  suo agente: chi leggeva l'indice credeva che il comando non ci fosse.
- fix(audit): `scripts/audit/system-health.py` contava come learning anche l'esempio di formato
  dentro il blocco di codice, quindi un clone pulito mostrava un 🔴 immeritato: la prima cosa che
  vedeva chi clonava era una luce rossa. Ora ignora i blocchi recintati e sotto le 3 voci non
  esprime un giudizio (una percentuale su 1 campione è rumore).
- fix(audit): rimosse da `link-lint-allow.txt` tre voci morte, fra cui i due path Qonto ora esistenti
  altrove: stavano mascherando un riferimento davvero rotto.

## [0.4.0] — feat: bonifica pre-pubblicazione + validazione degli slug

Un audit pre-pubblicazione ha mostrato che la sanificazione dell'export era **lessicale, non
semantica**: toglieva i nomi propri che aveva in lista, e si fermava lì. Quello che restava non
era un segreto, ma bastava a ricostruire l'azienda sorgente.

- fix(privacy): rimosso un indirizzo email reale da `os/protocols/external-writes.md` (+ `.en.md`). Era un
  **indirizzo email funzionante di una persona reale** presso un cliente telco, con nome e
  riferimento a un artefatto di trattativa. Dato personale di un terzo, in un repo pubblico.
- fix(privacy): i 6 ticket d'esempio usavano il prefisso ClickUp reale dell'istanza sorgente →
  `TASK-…`. Una impronta digitale del workspace, corta ma cercabile.
- fix(privacy): il verticale dell'istanza sorgente (segmenti di mercato e regolamento usato come
  driver di domanda) era cablato in 22 coppie di file. Ora è parametrizzato su
  `config/company.yaml`, seguendo il modello che `os/agents/AGENTS.md` già usava. NIS2
  sopravvive come *esempio* di driver regolatorio, non come il driver del lettore.
- fix(privacy): rimosse le affermazioni in prima persona sul settore ("Vendiamo cybersecurity",
  "siamo B2B2B", "dati scan PMI"). Un template generico non può dire al lettore in che mercato
  è. La guida operativa è conservata, riscritta come condizionale che punta a
  `zones/_root/context/COMPANY.md`.
- fix(convention): 24 esempi usavano due slug di agente ereditati dall'istanza sorgente →
  `[finance]` e `[product]`. Quei due agenti **non esistono in questo roster**: erano dell'istanza sorgente, e insegnavano
  all'adottante a violare la convenzione del repo in cui scrive.
- feat(audit): `scripts/audit/convention-check.py` — è il guardrail che avrebbe intercettato la
  riga sopra. Deriva il roster da `os/agents/*/` (nessuna lista da mantenere a mano) e verifica
  ogni `[slug]` negli esempi di commit. **Bloccante in CI.**
- fix(privacy): rimossi i riferimenti a `DEC-005` e a un audit interno del 2026-07-03, entrambi
  eventi dell'azienda sorgente citati in path che qui non esistono.

## [0.3.0] — feat: la parità IT/EN diventa un guardrail meccanico

Il layer bilingue esisteva senza nulla che ne verificasse la tenuta: una traduzione poteva
mancare, restare orfana o descrivere un comportamento superato, e niente lo segnalava. In un
template pubblico è il difetto peggiore, perché non rompe niente: l'utente anglofono legge
semplicemente istruzioni sbagliate.

- feat(audit): `scripts/audit/i18n-parity.py` — verifica tre difetti: **MISSING** (file base
  italiano senza variante), **ORPHAN** (variante senza file base), **STALE** (base modificato
  dopo la sua traduzione). La freschezza si misura sul timestamp dell'ultimo commit, non
  sull'mtime, che dopo un clone non dice niente. Legge anche i file non ancora committati, così
  dice la verità sul working tree. Allowlist in `scripts/audit/i18n-parity-allow.txt` per i file
  già in inglese (`README.md`, i reference della skill writing) e i README di cartella.
- feat(ci): `.github/workflows/audit.yml` — il check è **bloccante** accanto a secret-scan e
  link-lint. Richiede `fetch-depth: 0`, già presente.
- feat(i18n): aggiunto `CLAUDE.en.md`. Il kernel, cioè il file più importante del repo, era
  l'unico file di sistema italiano senza variante inglese: con `language: en` un adottante
  riceveva il kernel in italiano, in silenzio. Ora le coppie sono 142 e il check è verde.
- fix(agents): `os/agents/admin/commands/export-template.md` — l'export dichiarava una
  derivazione "meccanica" dall'istanza privata, ma una copia secca di `os/` **cancellerebbe il
  layer `.en.md`**, che vive solo qui e non nell'istanza sorgente. Il passo 2 ora dice che
  l'export è un **merge**: i file base si sovrascrivono, le varianti non si cancellano mai, e
  una variante il cui base è cambiato va ritradotta **prima** del push. Il passo 4 lo verifica
  con `i18n-parity.py --strict`.
- fix(cleanup): rimosso `os/skills/gmail/commands/test.md`, che conteneva la sola parola "test".
- fix(privacy): `CLAUDE.md` usava un cliente reale dell'istanza sorgente come esempio nel
  formato di commit → sostituito con `{cliente}`.
- Guardrail dei rituali aggiornati (close + session-rituals, IT ed EN) per includere il check.

## [0.2.1] — fix: la scrittura del cadence log passa da `start` a `close`

- fix(agents): `os/agents/ceo/commands/close.md` — nuovo passo 3 **Cadence log**, obbligatorio quanto
  la wiki di sessione. Prima l'aggiornamento di `direzione/ceo-cadence.md` era specificato **solo** nel
  passo 7 di `/ceo start`, cioè in mezzo al briefing: se la sessione proseguiva su altro, la scrittura
  saltava in silenzio e il cadence log diventava una falsa fonte di verità per tutte le sessioni
  successive che lo leggevano. Passi 3-9 rinumerati a 4-10.
- fix(agents): `os/agents/ceo/commands/start.md` — nuovo passo 2 **Cadence freshness check**, il
  controllo inverso dello stale session detector: se la wiki più recente è avanti di oltre 5 giorni
  rispetto al cadence log, il log è stale e si propone il riallineamento. Il passo 1 rileva la sessione
  senza wiki, il passo 2 la wiki senza cadence. Passi 2-8 rinumerati a 3-9; il passo 8 (ex 7) dichiara
  di non essere più l'unico punto di scrittura.
- fix(protocols): `os/protocols/session-rituals.md` — stessi due innesti nel rituale admin (START e
  CLOSE), più una regola comune: una scrittura obbligatoria non vive dentro un'interazione lunga.
- Varianti `.en.md` aggiornate in parallelo per tutti e tre i file.
- **Nota di zona**: `direzione` è `drive_master`, quindi il cadence log si scrive **sul Drive**, mai
  sullo snapshot `company/direzione/` (regola kernel §5). I passi nuovi lo dicono esplicitamente.
- Richiede `osctl publish` per distribuire su Drive.

## [0.2.0] — feat: bilingue IT/EN + protocollo lingua

- feat(protocols): `os/protocols/language.md` — lingua scelta nell'intervista iniziale
  (`config/company.yaml → language`), governa risposte, generazione md e variante dei file
  di sistema presentata/pubblicata; cambiabile in qualsiasi momento in chat
- feat(i18n): variante inglese `.en.md` accanto a ogni file di sistema (agenti, skill,
  protocolli, workflow, zone, context, bootstrap, ARCHITECTURE, system) — 142 file
- feat(osctl): `Config.language` + selezione variante in publish (con `en` i file di
  sistema vanno su Drive in inglese); fallback ai `*.example.yaml` su clone fresco
- feat(docs): `README.md` in inglese (primario) + `README.it.md`
- fix: refuso path `system/system/wiki` in opportunity-management

## [0.1.0] — template iniziale — feat: CompanyOS

Sistema operativo aziendale AI, template pubblico riusabile.

- Architettura a due piani: repo git = master del sistema (agenti, protocolli, guardrail,
  config); Google Drive = master operativo con ACL native per zona.
- 10 agenti (ceo, cos, sales, delivery, product, cto, finance, compliance, marketing, admin),
  skill curate, protocolli, workflow.
- `osctl`: bootstrap / publish / snapshot / acl-audit (git ↔ Drive).
- Viewer markdown standalone; guardrail meccanici (secret-scan, link-lint, frontmatter, health)
  in CI e pre-commit.
- Onboarding progressivo dei collaboratori (una zona alla volta, via intervista).
