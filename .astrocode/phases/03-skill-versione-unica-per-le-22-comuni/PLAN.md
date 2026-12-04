# Piano — Fase 3: una versione unica di ogni skill, frontmatter, ambito e nomi inglesi

Obiettivo: `os/skills/` contiene esattamente 32 skill (le 22 comuni nella versione scelta, le 2 solo
di company-os, le 8 in ingresso), ognuna in una cartella dal nome inglese esplicativo, con frontmatter
`name` (= cartella), `description` IT+EN entro 1024 caratteri e `ambito` dalla lista chiusa di 8 valori,
tutto controllato in CI. Il core porta la mappa dei rinomini (`tools/core/RENAMES`) che il pull usa per
migrare le istanze; un helper del core collega le skill in `.claude/skills/`; l'indice `SKILLS.md` è
generato. Canone vincolante: CONTEXT.md (decisioni 1–13), CRITERIA.md (C1–C17), ADR-003, ADR-006,
ADR-008, ADR-011, ADR-012, ADR-013. Formato del piano come la fase 2.

**Le tabelle A e B vanno approvate da Andrea prima di eseguire qualsiasi task** (decisioni 1 e 10, C13).
Le risposte si registrano sotto "Domande per Andrea".

## Ondate

L'esecuzione è sequenziale su un solo branch; le ondate sono la vista di pianificazione. Quasi ogni task
cambia un file elencato in `tools/core/MANIFEST` (o `tools/core/RENAMES`, che è nel MANIFEST) e deve
rigenerarlo nello stesso commit: per questo dalla W3 in poi la catena è obbligata (un file, un
proprietario per ondata).

| Ondata | Task | Perché in quest'ordine |
|---|---|---|
| W1 | t1, t2, t3 | infrastruttura a file disgiunti, nessuna skill toccata: pull con mappa (unico a rigenerare il MANIFEST), helper dei link (file nuovo), generatore dell'indice (file nuovo) |
| W2 | t4, t5, t6 | il controllo delle skill riusa il parser della mappa (t1) e quello del frontmatter (t3); setup e gancio SessionStart citano l'helper (t2); il workflow notturno lancia helper e generatore (t2, t3) |
| W3 | t7 | rinomina atomica delle 13 skill comuni, con la guardia dei vecchi nomi (t4) bloccante da qui |
| W4 | t8 | rinomina atomica di `ricerca-contesto` → `context-search` (kernel, gancio, config, test) |
| W5–W10 | t9 → t10 → t11 → t12 → t13 → t14 | contenuto delle 24 skill esistenti secondo la tabella A, raggruppate per ambito; catena per il MANIFEST |
| W11–W13 | t15 → t16 → t17 | le 8 skill in ingresso con `.en.md`, pulizia e righe della mappa; catena per MANIFEST e RENAMES |
| W14 | t18 | controllo delle skill e indice resi bloccanti su tutto, `SKILLS.md`/`.en.md` generati |
| W15 | t19 | changelog 0.13.0, MANIFEST alla nuova versione, gate finale su C1–C17 |

## Tabella A — le 22 skill comuni: versione scelta (da approvare)

K = si tiene la versione di company-os (più recente, già adattata al layout, con tutti i `.en.md`).
M = fusione: base company-os + blocchi generici dell'altro template, messi in `references/` e richiamati
dal corpo (decisione 8, C12); le sostituzioni di singoli termini (es. "PMI" → "cliente") si fanno nel
punto. Dall'altro template non si copia mai un dato d'istanza (id reale di una società di fatturazione,
numero di decisione d'istanza, nome di una regione, tag di ticket dall'aspetto reale).

| # | Skill (nome attuale) | Scelta | Motivo e lavoro |
|---|---|---|---|
| 1 | admin-controllo | K | differiscono solo i percorsi; company-os ha già quelli a zone |
| 2 | agent-creator | K | versione company-os allineata al layout `os/agents/`; nessuna aggiunta utile |
| 3 | audit-compliance | K | più completa; si neutralizza "cybersecurity" come settore fisso, NIS2 resta solo come esempio di framework |
| 4 | business-analysis | M | base company-os; gli esempi PMI/Partner si sostituiscono con quelli generici dell'altro template, in `references/examples.md` (+ `.en.md`) richiamato dal corpo |
| 5 | clickup | K | 12 file contro 6; i quattro nomi di PRD di un prodotto reale rimasti negli esempi diventano "Feature A/B/C"; le 5 differenze nei comandi si rivedono a mano e si prende solo una correzione generica |
| 6 | customer-success | M | base company-os; il lessico generico dell'altro template sostituisce le 11 menzioni di PMI/"venditori"; il glossario dei segmenti generici va in `references/segments.md` (+ `.en.md`) |
| 7 | erp | K | versione company-os, già generica |
| 8 | fatture-in-cloud | K | mai copiare dall'altro template (porta un id reale) |
| 9 | financial-import | K | versione company-os, confine con `erp` già scritto |
| 10 | gmail | K | 2 righe di differenza; si scarta il comando spazzatura `commands/test.md` dell'altro |
| 11 | investor-relations | K | più completa; si neutralizza "cybersecurity B2B" con un segnaposto di settore |
| 12 | opportunity-management | M | base company-os; dall'altro solo `crm-id` al posto di `hubspot-id` (nel punto) e la regola "stage dalla config dell'istanza" in `references/stages-from-config.md` (+ `.en.md`); NON lo script di pipeline né il funnel dell'altro |
| 13 | outbound-abm | K | versione company-os; "scadenza NIS2 / breach / cybersecurity" diventano "scadenza normativa / incidente / settore del cliente" |
| 14 | partner-onboarding | M | base company-os; "clienti pilota / prospect / utilizzo" dell'altro al posto delle 10 menzioni PMI/scan/assessment, il blocco generico in `references/pilot-lifecycle.md` (+ `.en.md`); si verifica il percorso del template di deliverable (se è d'istanza, diventa segnaposto) |
| 15 | presentations | K | 16 file contro 1; si aggiornano i percorsi interni alla rinomina |
| 16 | pricing | K | versione company-os, con owner degli output già separati |
| 17 | qa-testing | K | versione company-os, già generica |
| 18 | qonto | K | si neutralizza il nome di una banca specifica in `commands/sync-balance.md` |
| 19 | skill-creator | K | versione company-os; il modello di skill che genera si aggiorna al nuovo frontmatter |
| 20 | spreadsheets | K | 2 righe di differenza, company-os più recente |
| 21 | stripe | K | versione company-os, già generica |
| 22 | writing | K | versione company-os; le 3 reference solo inglesi ricevono il gemello (vedi Domanda 4) |

## Tabella B — nomi nuovi e ambito delle 32 skill (da approvare)

`=` nome invariato. Le righe marcate ⚑ si scostano dalla proposta della ricerca perché il nome proposto
fa fallire C2 o C5 (vedi Domanda 1). Ogni riga con nome cambiato è una riga di `tools/core/RENAMES`,
anche per le skill in ingresso (le istanze possono averle sotto il vecchio nome).

| Nome d'origine | Nome nuovo | Ambito | Provenienza |
|---|---|---|---|
| admin-controllo | admin-management-control | finanza | comune |
| agent-creator | = | sistema | comune |
| audit-compliance | = | compliance | comune |
| business-analysis | = | prodotto-dati | comune |
| clickup | clickup-task-sync | strumenti | comune |
| customer-success | = | vendite | comune |
| erp | erp-sync | finanza | comune |
| fatture-in-cloud | ⚑ invoicing-sync | finanza | comune |
| financial-import | financial-export-analysis | finanza | comune |
| gmail | gmail-reading | strumenti | comune |
| investor-relations | = | finanza | comune |
| opportunity-management | = | vendite | comune |
| outbound-abm | ⚑ account-based-outreach | vendite | comune |
| partner-onboarding | = | vendite | comune |
| presentations | presentations-and-reports | scrittura | comune |
| pricing | pricing-strategy | finanza | comune |
| qa-testing | = | prodotto-dati | comune |
| qonto | qonto-banking | finanza | comune |
| skill-creator | = | sistema | comune |
| spreadsheets | spreadsheet-generation | strumenti | comune |
| stripe | stripe-payments | finanza | comune |
| writing | business-writing | scrittura | comune |
| operating-rhythm | = | organizzazione | solo company-os |
| ricerca-contesto | context-search | sistema | solo company-os |
| analysis | analysis-frameworks | prodotto-dati | in ingresso |
| b2b-saas | ⚑ saas-business-strategy | prodotto-dati | in ingresso |
| communication | communication-principles | scrittura | in ingresso |
| content-library | = | scrittura | in ingresso |
| data-metrics | metrics-tracking | prodotto-dati | in ingresso |
| naming-strategist | = | scrittura | in ingresso |
| notebooklm | notebooklm-research | strumenti | in ingresso |
| publish-to-drive | = | strumenti | in ingresso |

Totale 32 (finanza 8, scrittura 5, prodotto-dati 5, strumenti 5, vendite 4, sistema 3, compliance 1,
organizzazione 1). `RENAMES` finale: 19 righe (14 skill di company-os + 5 in ingresso).

## Scelte di progetto fissate dal piano (valgono per tutti i task)

- **Sorgenti in sola lettura.** `$SIB` = la cartella delle skill del template gemello; `$PTD` = il
  `SKILL.md` di `publish-to-drive` nell'istanza con la versione migliore. I due percorsi assoluti li dà
  l'orchestratore nel brief dell'esecutore: **non si scrivono mai** in un file del repo (C17), nemmeno
  nei messaggi di commit. Non si nomina il template gemello né l'istanza.
- **Frontmatter delle skill**, identico in `SKILL.md` e `SKILL.en.md` (decisione 4, ADR-011):

  ```yaml
  ---
  name: business-writing
  description: "IT: <testo italiano: cosa fa e quando usarla> EN: <English text: what it does and when to use it>"
  ambito: scrittura
  ---
  ```

  Solo queste tre chiavi (in `context-search` si tolgono `status` e `area`: per le skill vale ADR-011,
  la regola `status`/`area` del kernel riguarda i file operativi). `description` è una stringa tra
  doppi apici su una riga, comincia con `IT: `, contiene una sola volta ` EN: `; niente `"`, `\`, `<`,
  `>` al suo interno (si usano « » o ' '). Ogni parte 300–480 caratteri, totale ≤ 1000 (il controllo
  blocca sopra 1024 e sotto 150 per parte). I dettagli vanno nel corpo (decisione 11). `ambito` ∈
  {`scrittura`, `organizzazione`, `sistema`, `vendite`, `finanza`, `prodotto-dati`, `compliance`,
  `strumenti`}, minuscolo, esatto. Nomi: `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤ 64, senza `claude`/`anthropic`,
  senza i token `controllo`, `ricerca`, `contesto`, `fatture`.
- **Mappa dei rinomini** `tools/core/RENAMES` (nel MANIFEST, quindi arriva alle istanze): righe
  `<vecchio> <nuovo>`, commenti `#`, righe vuote ammesse; cumulativa (le righe non si tolgono mai).
  Validazione in `sync.py → parse_renames(text)`, riusata da `skill-check.py`: slug validi, vecchio ≠
  nuovo, nessun vecchio ripetuto, nessun nuovo ripetuto, nessun nuovo che sia anche un vecchio (niente
  catene né cicli: quando una skill già rinominata cambia ancora nome, la riga esistente si aggiorna al
  nome finale e se ne aggiunge una per il nome intermedio). Mappa non valida nella sorgente → exit 2,
  niente scritto. Sorgente senza `RENAMES` → pull come oggi.
- **Pull con la mappa** (`do_pull`, fase di pianificazione, visibile con `--dry-run`): la mappa si legge
  dalla SORGENTE. Per ogni coppia con `os/skills/<vecchio>/` presente nell'istanza: (a) i file del
  vecchio MANIFEST seguono la logica attuale (rimossi se intatti, avviso se modificati in locale);
  (b) ogni file non del core sotto la vecchia cartella si sposta in `os/skills/<nuovo>/` con lo stesso
  sottopercorso, byte per byte; se la destinazione esiste o è un file del nuovo MANIFEST → avviso di
  collisione, il file resta dov'è, mai sovrascritto né cancellato; (c) `os/local/skills/<nuovo>/`
  presente → avviso (la skill locale ombreggia quella del core). Poi la scansione dei riferimenti, che
  **segnala e non modifica**: file di testo (`.md .yaml .yml .json .txt .sh .py`, ≤ 1 MB) sotto
  `os/local/`, `zones/`, `config/` (esclusi `*.example.yaml`), `CLAUDE.md`, `CLAUDE.en.md`,
  `os/skills/SKILLS*.md`, `os/agents/AGENTS*.md`; corrispondenza `skills/<vecchio>` seguito da un
  carattere che non sia lettera minuscola, cifra o trattino, oppure fine riga, per ogni vecchio nome, e il token intero
  (`(?<![a-z0-9-])<vecchio>(?![a-z0-9-])`) solo per i vecchi nomi composti con trattino (i nomi di una
  parola come `pricing` sono parole comuni). Output: sezione "Rinomini" (spostamenti, collisioni) e
  sezione "Riferimenti ai vecchi nomi da sistemare a mano" (`file:riga: vecchio → nuovo`) in
  `print_summary` e in `--report`; gli spostamenti contano come cambiamento (`changed=true`). Ordine di
  scrittura: aggiunti/aggiornati, spostamenti, rimozioni, potatura delle cartelle vuote, MANIFEST per
  ultimo. Idempotente: al secondo pull non c'è più nessuna vecchia cartella, quindi nulla da fare.
- **Helper dei link** `tools/hooks/link-skills.py` (core, stdlib, nessuna dipendenza da `tools/osctl/`):
  `python3 tools/hooks/link-skills.py [--root DIR] [--copy] [--check] [--quiet]`. Per ogni
  `os/skills/<n>/SKILL.md` e `os/local/skills/<n>/SKILL.md` crea `.claude/skills/<n>` come link
  simbolico **relativo** (`../../os/skills/<n>`); collisione core/locale → vince la locale, con avviso.
  Avviso se `name` del frontmatter ≠ cartella (lettura minima per regex, solo `name`). Gestisce solo le
  voci sue: link che puntano dentro `os/skills/` o `os/local/skills/`, e copie con il marcatore
  `.claude/skills/<n>/.company-os-skill` (contiene il percorso sorgente). Toglie i suoi link rotti e le
  sue copie senza sorgente; non tocca mai una voce non sua (avviso se ha il nome di una skill). Copia
  (`shutil.copytree`, con marcatore) quando c'è `--copy`, quando `os.name == "nt"` o quando
  `os.symlink` solleva `OSError`; una copia si riscrive se la sorgente è cambiata. `--check`: non
  scrive, elenca cosa farebbe, exit 1 se una skill non ha `SKILL.md` leggibile o ha `name` ≠ cartella.
  `--quiet`: non stampa nulla quando non cambia nulla (regola Voice); altrimenti una riga di sintesi
  più gli avvisi. `.claude/` resta fuori dal MANIFEST e da git (`.gitignore`: `.claude/skills/`).
  Lo lanciano: `/admin setup` (nuova Fase 4c), un gancio `SessionStart` registrato da `link-hook.py`
  (sulla macchina della persona), e il workflow notturno in modalità `--check` (gira su GitHub e non
  può creare link sulla macchina di nessuno; vedi Domanda 5).
- **Generatore dell'indice** `tools/core/skills-index.py` (core, così le istanze possono rigenerare il
  proprio indice con le skill locali): `python3 tools/core/skills-index.py [--root DIR] [--check]`.
  Contiene `parse_frontmatter(text)` (parser minimo del sottoinsieme sopra: `chiave: valore`, valore
  semplice o tra doppi apici), riusato da `skill-check.py`. Scrive `os/skills/SKILLS.md` (parte IT
  della description) e `os/skills/SKILLS.en.md` (parte EN): intestazione "generato, non editare a
  mano" con il comando, poi una sezione per ambito nell'ordine fisso della lista, righe ordinate per
  nome, ciascuna con `name`, percorso in backtick (`os/skills/<n>/SKILL.md` o `os/local/skills/...`,
  marcata locale) e description; una skill senza frontmatter valido finisce in una sezione "Da
  sistemare" senza far fallire il generatore. Output deterministico. `--check` → exit 1 se i file
  differiscono dal generato, nominando il file. Gli indici restano in `CORE_EXCLUDE`.
- **Controllo delle skill** `scripts/audit/skill-check.py` (guardrail del template, con selftest):
  `python3 scripts/audit/skill-check.py [--root DIR] [--renames | --frontmatter] [--skill NOME ...]`;
  senza opzioni fa tutto. Frontmatter (skill del core `os/skills/*/SKILL.md`): si analizza, chiavi e
  formato come sopra, IT/EN uguali, `SKILL.en.md` presente, `name` == cartella e regole di nome,
  ambito in lista, parti IT/EN presenti con ≥ 150 caratteri ciascuna e almeno una parola funzione della
  lingua (IT: `il|la|per|che|di|con`; EN: `the|and|for|to|with|of`), totale ≤ 1024, nessun `SKILL.md`
  oltre il primo livello. Completezza (C12): ogni riferimento relativo `references/…`, `commands/…`,
  `assets/…` in backtick o link markdown dentro i file della skill apre un file esistente; ogni file
  sotto `<skill>/references|commands|assets/` (i `.en.md` valgono come gemelli del base) è citato da
  almeno un altro file della skill per percorso o per nome senza estensione. Rinomini (C5, C6): mappa
  valida (`parse_renames` di `sync.py` caricato con `importlib`), nessuna chiave esistente come
  cartella, ogni valore cartella esistente; su `git ls-files` meno `tools/core/RENAMES`,
  `system/CHANGELOG*.md`, `system/wiki/`, `.astrocode/`: nessun `skills/<vecchio>([/`'") ]|$)` e, per
  i vecchi nomi con trattino, nessuna occorrenza a confine di parola come `git grep -w` (caratteri di
  parola `[A-Za-z0-9_]`). Ogni errore nomina skill o file:riga; exit 1 se ce n'è almeno uno.
  Bloccante in `audit.yml`: `--renames` da t7, tutto da t18.
- **Quali parole NON si rinominano.** Solo i riferimenti alla skill (percorso `os/skills/<vecchio>`,
  nome in backtick o dopo "skill", comando `/finance <skill> …`, esempi di commit della skill). Restano
  le chiavi d'integrazione (`stripe`, `qonto`, `erp`, `fatture_in_cloud`, `clickup`, `gmail` in
  `config/integrations.example.yaml` e negli script), i nomi dei prodotti ("Fatture in Cloud",
  "ClickUp"), gli strumenti MCP (`mcp__clickup__*`), i tag e le parole comuni (`pricing`, `writing`).
  Ogni sostituzione si rivede nel diff, mai un `sed` cieco sul repo.
- **MANIFEST verde a ogni commit.** Ogni task che cambia un file elencato nel MANIFEST (compresi
  `RENAMES`, i file delle skill, `sync.py`, `link-hook.py`, setup, kernel) chiude con
  `python3 tools/core/sync.py --update-manifest` alla versione corrente **0.12.0** e `--check` verde.
  I file nuovi sotto una radice del core sono solo un avviso finché una rigenerazione non li include.
  Solo t19 aggiunge la voce di changelog 0.13.0 e cambia versione (stessa scelta delle fasi 1 e 2:
  nessun guardrail bloccante chiede la voce a ogni commit; `--check` sul master confronta solo
  versione del MANIFEST e voce più recente).
- **Rinomine.** `git mv` della cartella intera in un solo commit (i18n-parity data i file per percorso
  con `--no-renames`: `.md` e `.en.md` spostati insieme prendono lo stesso timestamp).
- **Regole di commit per ogni task.** Ogni `.md` nuovo o modificato e il suo `.en.md` nello stesso
  commit. Prima di committare si eseguono i passi bloccanti di `audit.yml`:
  `bash scripts/audit/secret-scan.sh`, `python3 scripts/audit/link-lint.py --strict`,
  `python3 scripts/audit/ledger-check.py`, `python3 -m unittest discover -s scripts/audit/tests`,
  `python3 scripts/audit/convention-check.py --strict`, `python3 scripts/audit/i18n-parity.py --strict`,
  `python3 tools/core/sync.py --check`, più `skill-check.py` nella forma bloccante del momento. Repo
  pubblico (C17): nessun nome d'istanza, d'azienda, di cliente, di persona, del template gemello, di
  strumenti privati, nessun `/Users/`, `/home/`, `C:\Users`, `~/.claude/skills`, nessun id reale,
  email solo `example.com` o segnaposto. Nessun `AGENT.md` toccato (C14). Nessuna nuova esenzione in
  `i18n-parity-allow.txt` o `link-lint-allow.txt` per percorsi sotto `os/skills/` (C11). Commit in
  inglese `<categoria>: <sintesi>`; solo t19 porta `(0.13.0)`.

## Task

### t1 — Il pull legge la mappa dei rinomini: sposta, segnala, è idempotente
- **id:** t1
- **files:** `tools/core/sync.py` `tools/core/RENAMES` `scripts/audit/tests/test_core_sync.py` `os/protocols/sync.md` `os/protocols/sync.en.md` `tools/core/MANIFEST`
- **depends_on:** —
- **criteri:** C6, C7, C16
- **test-first.** In `test_core_sync.py` una classe nuova con due master finti (v1 con
  `os/skills/vecchia-skill/SKILL.md` e `references/r.md`; v2 con gli stessi file sotto
  `os/skills/nuova-skill/` e `tools/core/RENAMES` = `vecchia-skill nuova-skill`), nomi sintetici,
  mai quelli reali. Casi: istanza pulita → dopo il pull v2 nessuna `vecchia-skill/`, file identici
  sotto il nome nuovo, `--check` exit 0; file locale `os/skills/vecchia-skill/note.md` → finisce in
  `nuova-skill/note.md` con lo stesso sha256; `CLAUDE.md`, `os/local/regole.md`,
  `zones/x/CLAUDE.md`, `config/company.yaml` che citano `os/skills/vecchia-skill/SKILL.md` o il token
  `vecchia-skill` → elencati in stdout e nel `--report` con file e vecchio nome, sha256 invariati;
  `config/company.example.yaml` non scansionato; `vecchia-skill-extra` non segnalato; file del core
  modificato in locale nella vecchia cartella → avviso, resta; collisione (destinazione già presente,
  `os/local/skills/nuova-skill/` presente) → avviso, niente sovrascritto; `--dry-run` → elenca lo
  spostamento e l'albero resta identico (hash di tutti i file prima/dopo); secondo pull → nessun file
  aggiunto, aggiornato, spostato o rimosso, `changed=false`; mappa non valida nella sorgente (slug con
  maiuscole, vecchio ripetuto, catena `a b` + `b c`, `a a`) → exit 2 e nulla scritto; sorgente senza
  `RENAMES` → comportamento attuale. Test unitari di `parse_renames`. Poi l'implementazione secondo le
  scelte fissate (funzioni `parse_renames`, pianificazione degli spostamenti, scansione dei
  riferimenti; docstring aggiornata), `tools/core/RENAMES` con solo l'intestazione di commento (formato,
  regola cumulativa, niente catene, ADR-013), sezione nuova "Skill rinominate" in `os/protocols/sync.md`
  e `.en.md` (cosa sposta, cosa segnala, cosa non tocca). Chiudere con `--update-manifest` (0.12.0).

### t2 — Helper che collega le skill in .claude/skills
- **id:** t2
- **files:** `tools/hooks/link-skills.py` `scripts/audit/tests/test_link_skills.py`
- **depends_on:** —
- **criteri:** C8, C9, C16
- **test-first.** In cartelle temporanee con `os/skills/a/`, `os/skills/b/`, `os/local/skills/c/` e
  `os/local/skills/b/` (collisione): primo lancio → exit 0, `.claude/skills/{a,b,c}/SKILL.md` si
  aprono e sono identici alla sorgente, `b` punta alla locale con avviso, `os.readlink` relativo e
  senza percorsi assoluti, nient'altro in `.claude/skills/`; secondo lancio → stesso elenco, nessun
  errore, con `--quiet` stdout vuoto; tolta `os/local/skills/c/` e rilanciato → nessun link rotto
  (`os.path.islink` e non `exists`); una cartella e un file propri in `.claude/skills/` (uno con il nome
  di una skill) restano intatti, con avviso; un link rotto non suo resta; `name` ≠ cartella → avviso,
  e `--check` exit 1; `--check` non crea nulla; ramo copia sia con `--copy` sia con `os.symlink`
  forzato a sollevare `OSError` (modulo caricato con `importlib`) → file normali identici con il
  marcatore, aggiornati dopo una modifica della sorgente, rimossi quando la sorgente sparisce; uscita
  0 anche senza `os/local/skills/`. Poi l'helper secondo le scelte fissate. File nuovo sotto
  `tools/hooks/`: avviso di `--check`, MANIFEST invariato.

### t3 — Generatore dell'indice delle skill
- **id:** t3
- **files:** `tools/core/skills-index.py` `scripts/audit/tests/test_skills_index.py`
- **depends_on:** —
- **criteri:** C10, C16
- **test-first.** Radice finta con tre skill del core su due ambiti e una skill locale: il generatore
  scrive i due indici con le sezioni nell'ordine fisso degli ambiti, ogni skill una sola volta, parte IT
  nel `.md` e parte EN nel `.en.md`, la locale marcata; due esecuzioni → file identici; `--check` exit 0
  subito dopo, exit 1 (con il nome del file) dopo aver cambiato una description o aggiunto una skill;
  una skill senza frontmatter → sezione "Da sistemare", exit 0; `parse_frontmatter` legge una
  description tra apici che contiene `: ` e coincide con `yaml.safe_load` quando PyYAML c'è
  (`skipUnless`). Poi lo script. Gli indici del repo non si toccano qui (diventano generati in t18).

### t4 — Guardrail skill-check: frontmatter, completezza, vecchi nomi
- **id:** t4
- **files:** `scripts/audit/skill-check.py` `scripts/audit/tests/test_skill_check.py`
- **depends_on:** t1, t3
- **criteri:** C2, C3, C4, C5, C6, C12, C16
- **test-first.** Fixture in repo git temporanei (`git init`, file committati) con una skill valida:
  repo pulito → exit 0. Ogni corruzione → exit 1 e l'output nomina la skill o il file: description a
  1025 caratteri, senza parte EN, senza parte IT, assente (C3 a–d); `ambito: marketing`, assente,
  `Vendite`, vuoto (C4 a–d); `name` ≠ cartella; frontmatter IT ≠ EN; `SKILL.en.md` mancante; nome con
  maiuscole, > 64 caratteri, con `claude`, con il token `fatture`; `SKILL.md` a due livelli;
  `references/x.md` citato ma assente; file orfano in `commands/`; `RENAMES` con chiave esistente come
  cartella o valore inesistente; un file tracciato che cita `skills/vecchia/` o il token
  `vecchia-skill`; le stesse citazioni dentro `tools/core/RENAMES`, `system/CHANGELOG.md`,
  `system/wiki/`, `.astrocode/` → ignorate; `--skill` limita il controllo del frontmatter;
  `--renames` salta il frontmatter. Poi lo script secondo le scelte fissate. Non ancora in
  `audit.yml` (entra in t7).

### t5 — Gancio SessionStart, Fase 4c di setup, .gitignore
- **id:** t5
- **files:** `tools/hooks/link-hook.py` `scripts/audit/tests/test_link_hook.py` `os/agents/admin/commands/setup.md` `os/agents/admin/commands/setup.en.md` `.gitignore` `tools/core/MANIFEST`
- **depends_on:** t1, t2, t3
- **criteri:** C8, C16
- **test-first.** In `test_link_hook.py`: dopo il lancio ci sono il gancio `UserPromptSubmit` attuale
  e un gancio `SessionStart` con comando
  `python3 "$CLAUDE_PROJECT_DIR"/tools/hooks/link-skills.py --root "$CLAUDE_PROJECT_DIR" --quiet`;
  secondo lancio → file identico (sha256); chiavi e ganci propri conservati; nessun percorso assoluto.
  Poi `link-hook.py` (registra entrambi, riconosciuti dal comando, docstring aggiornata). In setup IT/EN
  nuova "Fase 4c — Collega le skill a Claude Code" dopo la 4b: `python3 tools/hooks/link-skills.py`,
  cosa fa (link relativi in `.claude/skills/`, locale prima del core, copia su Windows), che il gancio
  SessionStart lo rilancia a ogni sessione, che `.claude/skills/` è dell'istanza e fuori da git e dal
  MANIFEST, e che le skill appena collegate potrebbero comparire dalla sessione successiva; in Fase 5
  il controllo `python3 tools/hooks/link-skills.py --check`; una riga nel recap di Fase 6. `.gitignore`:
  `.claude/skills/`. **Verifica reale, documentata nel riepilogo del task:** in una cartella
  temporanea con `.claude/skills/prova/SKILL.md` con `name`, `description` e `ambito`, se la CLI
  `claude` è disponibile si lancia una richiesta non interattiva con timeout che chieda l'elenco delle
  skill e si annota se `prova` compare e se `ambito` dà errore; se la CLI non c'è, si annota "non
  verificato" (lo copre l'accettazione). Il ripiego (`ambito` sotto `metadata:`) si pianifica solo se
  la verifica mostra un rifiuto. Chiudere con `--update-manifest` (0.12.0; entrano `link-skills.py` e
  `skills-index.py`).

### t6 — Il pull notturno rigenera l'indice e controlla le skill caricabili
- **id:** t6
- **files:** `.github/workflows/core-sync.yml`
- **depends_on:** t2, t3
- **criteri:** C8, C10
- **test-after** (comportamento coperto dai test di t2 e t3). Dopo il passo "Tira il core", due passi:
  "Rigenera l'indice delle skill" (`python3 tools/core/skills-index.py --root .` se il file esiste:
  l'indice dell'istanza con le skill locali entra nella stessa PR, così il link-lint dell'istanza non
  si rompe sui percorsi rinominati) e "Controlla che le skill siano caricabili"
  (`python3 tools/hooks/link-skills.py --root . --check` se il file esiste; non scrive: i link li crea
  il gancio SessionStart sulla macchina della persona). Commento in testa che lo spiega. Verificare che
  il YAML si analizzi (PyYAML se c'è) e che i passi stiano prima di "Branch core-sync, commit e PR".
  File fuori dal core: MANIFEST invariato.

### t7 — Rinomina atomica delle 13 skill comuni
- **id:** t7
- **files:** `os/skills/` (13 cartelle: admin-controllo, clickup, erp, fatture-in-cloud, financial-import, gmail, outbound-abm, presentations, pricing, qonto, spreadsheets, stripe, writing → nomi della tabella B; più i riferimenti incrociati in `operating-rhythm/SKILL*.md`) `os/skills/SKILLS.md` `os/skills/SKILLS.en.md` `os/agents/admin/commands/setup.md` `os/agents/admin/commands/setup.en.md` `scripts/audit/i18n-parity-allow.txt` `.github/workflows/audit.yml` `tools/core/RENAMES` `tools/core/MANIFEST`
- **depends_on:** t4, t5, t6
- **criteri:** C1, C5, C6, C13, C14, C16
- **test-first** nel senso del guardrail: prima si aggiungono le 13 righe a `RENAMES` e si lancia
  `skill-check.py --renames` → deve fallire elencando ogni riferimento da aggiornare (lista di lavoro).
  Poi `git mv` delle 13 cartelle e aggiornamento di ogni riferimento: percorsi interni a
  `presentations-and-reports` (≈ 32 righe, anche `.js`, `.html`, `render.sh`), riferimenti incrociati
  `financial-export-analysis` ↔ `erp-sync`, `qonto-banking/commands/reconcile*` → `invoicing-sync`,
  `account-based-outreach` → `business-writing`, `operating-rhythm` → `gmail-reading` /
  `clickup-task-sync`, `partner-onboarding` → `pricing-strategy` se cita la skill, comandi e esempi di
  commit dentro le skill (`/finance invoicing-sync …`, `[finance] invoicing-sync: …`), tabella delle
  integrazioni in setup IT/EN (solo i nomi di skill, non le chiavi `integrations.yaml → …`), percorsi
  nei due indici scritti a mano, le tre voci di `writing/references/` in `i18n-parity-allow.txt`
  spostate al nuovo percorso (le toglie t14). In `audit.yml` passo bloccante nuovo "Skill check (blocca
  su vecchi nomi e mappa incoerente)" con `python3 scripts/audit/skill-check.py --renames`. Nessun
  `AGENT.md` cambia (verificato: non citano queste skill). Contenuti delle skill invariati oltre ai
  riferimenti. Gate: `skill-check.py --renames` exit 0, link-lint, i18n-parity, unittest. Chiudere con
  `--update-manifest` (0.12.0); nessuna voce del MANIFEST sotto un vecchio nome.

### t8 — Rinomina atomica di ricerca-contesto in context-search
- **id:** t8
- **files:** `os/skills/ricerca-contesto/` → `os/skills/context-search/` `os/kernel/core.md` `os/kernel/core.en.md` `tools/hooks/supervisor.sh` `config/company.example.yaml` `scripts/audit/tests/test_ricerca_contesto.py` → `scripts/audit/tests/test_context_search.py` `scripts/audit/tests/test_supervisor_hook.py` `scripts/audit/tests/test_core_sync.py` `os/skills/SKILLS.md` `os/skills/SKILLS.en.md` `tools/core/RENAMES` `tools/core/MANIFEST`
- **depends_on:** t7
- **criteri:** C2, C3, C4, C5, C6, C16
- **test-first.** Prima si cambiano i test: `test_supervisor_hook.py` si aspetta `context-search` (e non
  più il vecchio nome) nel promemoria IT ed EN; `test_context_search.py` (rinominato con `git mv`)
  si aspetta `name: context-search` in entrambi i file, il formato di description e `ambito: sistema`;
  in `test_core_sync.py` fixture e `test_core_areas_present` usano `os/skills/context-search/`.
  Riga `ricerca-contesto context-search` in `RENAMES`. Poi `git mv` della cartella, frontmatter nuovo
  IT/EN (solo le tre chiavi, description nel formato fissato), kernel IT/EN (regola della skill di base,
  percorso, esempio della riga di trasparenza `Skills: context-search`), promemoria del gancio IT/EN,
  commento in `config/company.example.yaml`, indici. Gate: lo stesso di t7, più
  `echo '{"hook_event_name":"UserPromptSubmit","prompt":"ciao"}' | tools/hooks/supervisor.sh` → exit 0
  e nomina `context-search`; `skill-check.py --frontmatter --skill context-search` exit 0. Chiudere con
  `--update-manifest` (0.12.0).

### t9 — Skill di finanza (8, tutte K): frontmatter e pulizia
- **id:** t9
- **files:** `os/skills/admin-management-control/` `os/skills/erp-sync/` `os/skills/invoicing-sync/` `os/skills/financial-export-analysis/` `os/skills/investor-relations/` `os/skills/pricing-strategy/` `os/skills/qonto-banking/` `os/skills/stripe-payments/` `tools/core/MANIFEST`
- **depends_on:** t8
- **criteri:** C2, C3, C4, C11, C12, C17
- **test-after** (il controllo è `skill-check.py`, testato in t4). Per ognuna: frontmatter IT/EN
  (`ambito: finanza`) al posto del titolo nudo in testa; righe A1, A7, A8, A9, A11, A16, A18, A21:
  neutralizzare "cybersecurity B2B" in investor-relations, il nome di banca in
  `qonto-banking/commands/sync-balance*.md`; nessuna copia dall'altro template. Gate:
  `skill-check.py --frontmatter --skill <le 8>` exit 0, greps di C17 sulle 8 cartelle. Chiudere con
  `--update-manifest` (0.12.0).

### t10 — customer-success e opportunity-management (M)
- **id:** t10
- **files:** `os/skills/customer-success/` `os/skills/opportunity-management/` `tools/core/MANIFEST`
- **depends_on:** t9
- **criteri:** C2, C3, C4, C11, C12, C17
- **test-after.** Righe A6 e A12: confronto con `$SIB/customer-success` e `$SIB/opportunity-management`
  in sola lettura; in customer-success il lessico generico al posto di PMI/"venditori" nel corpo e
  `references/segments.md` + `.en.md` richiamato dal corpo; in opportunity-management `crm-id` al posto
  di `hubspot-id` nel punto (anche `.en.md` e comandi) e `references/stages-from-config.md` + `.en.md`
  richiamato dal corpo, senza script di pipeline né funnel. Frontmatter `ambito: vendite`. Nessun dato
  d'istanza dall'altro template. Gate come t9. Chiudere con `--update-manifest` (0.12.0).

### t11 — partner-onboarding (M) e account-based-outreach (K)
- **id:** t11
- **files:** `os/skills/partner-onboarding/` `os/skills/account-based-outreach/` `tools/core/MANIFEST`
- **depends_on:** t10
- **criteri:** C2, C3, C4, C11, C12, C17
- **test-after.** Riga A14: lessico "clienti pilota / prospect / utilizzo" al posto delle 10 menzioni
  PMI/scan/assessment, blocco generico in `references/pilot-lifecycle.md` + `.en.md` richiamato dal
  corpo; il percorso del template di deliverable: se è d'istanza diventa un segnaposto `{…}` o un
  rimando alla config. Riga A13: "scadenza NIS2 / breach / cybersecurity" → "scadenza normativa /
  incidente / settore del cliente". Frontmatter `ambito: vendite`. Gate come t9. Chiudere con
  `--update-manifest` (0.12.0).

### t12 — business-analysis (M), qa-testing e audit-compliance (K)
- **id:** t12
- **files:** `os/skills/business-analysis/` `os/skills/qa-testing/` `os/skills/audit-compliance/` `tools/core/MANIFEST`
- **depends_on:** t11
- **criteri:** C2, C3, C4, C11, C12, C17
- **test-after.** Riga A4: gli esempi PMI/Partner del corpo si riducono a un rimando e gli esempi
  generici dell'altro template vanno in `references/examples.md` + `.en.md` (anche nel corpo inglese).
  Riga A3: "cybersecurity" non più settore fisso, NIS2 solo come esempio tra i framework. Frontmatter:
  `prodotto-dati` (business-analysis, qa-testing), `compliance` (audit-compliance). Gate come t9.
  Chiudere con `--update-manifest` (0.12.0).

### t13 — Skill strumenti: clickup-task-sync, gmail-reading, spreadsheet-generation (K)
- **id:** t13
- **files:** `os/skills/clickup-task-sync/` `os/skills/gmail-reading/` `os/skills/spreadsheet-generation/` `tools/core/MANIFEST`
- **depends_on:** t12
- **criteri:** C2, C3, C4, C11, C12, C17
- **test-after.** Riga A5: i nomi di PRD di prodotto diventano "Feature A", "Feature B", "Feature C"
  (IT/EN, anche nei comandi); le 5 differenze dei comandi rispetto a `$SIB/clickup` si leggono una per
  una e si porta solo una correzione generica, annotando nel messaggio di commit quali e perché; id di
  workspace/liste/spazi solo come segnaposto. Riga A10: nessun `commands/test.md`. Riga A20: invariata
  oltre al frontmatter. Frontmatter `ambito: strumenti`. Gate come t9. Chiudere con
  `--update-manifest` (0.12.0).

### t14 — Scrittura, sistema, organizzazione: presentations-and-reports, business-writing, agent-creator, skill-creator, operating-rhythm
- **id:** t14
- **files:** `os/skills/presentations-and-reports/` `os/skills/business-writing/` `os/skills/agent-creator/` `os/skills/skill-creator/` `os/skills/operating-rhythm/` `scripts/audit/i18n-parity-allow.txt` `tools/core/MANIFEST`
- **depends_on:** t13
- **criteri:** C2, C3, C4, C11, C12, C17
- **test-after.** Frontmatter: `scrittura` (presentations-and-reports, business-writing), `sistema`
  (agent-creator, skill-creator), `organizzazione` (operating-rhythm). Riga A22 (secondo la risposta
  alla Domanda 4): ognuna delle tre reference solo inglesi (`examples`, `phrases`, `structures`) passa
  con `git mv` a `<nome>.en.md` e riceve un `<nome>.md` italiano riscritto per l'italiano (non tradotto
  parola per parola); le tre voci tolte da `i18n-parity-allow.txt`, con il loro commento. Riga A19:
  il modello di skill che skill-creator genera usa il frontmatter fissato (nome inglese kebab-case,
  description IT/EN, ambito della lista, dove metterla: `os/local/skills/` nell'istanza), e chiude
  con `python3 tools/hooks/link-skills.py` e `python3 tools/core/skills-index.py`. Riga A15:
  `presentations-and-reports` mantiene tutti i suoi file (C12: non scende sotto i file di partenza),
  il corpo cita `brand/` e `report/`. Gate come t9, più
  `python3 scripts/audit/i18n-parity.py --strict`. Chiudere con `--update-manifest` (0.12.0).

### t15 — Skill in ingresso, prodotto-dati: analysis-frameworks, saas-business-strategy, metrics-tracking
- **id:** t15
- **files:** `os/skills/analysis-frameworks/` `os/skills/saas-business-strategy/` `os/skills/metrics-tracking/` `tools/core/RENAMES` `tools/core/MANIFEST`
- **depends_on:** t14
- **criteri:** C1, C2, C3, C4, C6, C11, C12, C17
- **test-after.** Da `$SIB/analysis`, `$SIB/b2b-saas`, `$SIB/data-metrics` in sola lettura: corpo
  ripulito da nomi d'azienda, clienti, istanze, id e percorsi personali; percorsi adattati al layout di
  company-os (`company/<zona>/…`, `vault/…`, `config/…`, segnaposto `{company}`); `SKILL.en.md` scritto
  per ognuna; frontmatter `ambito: prodotto-dati`. Righe `analysis analysis-frameworks`,
  `b2b-saas saas-business-strategy`, `data-metrics metrics-tracking` in `RENAMES`. Gate:
  `skill-check.py --renames` e `--frontmatter --skill <le 3>` exit 0, greps di C17 (anche
  `[A-Za-z0-9_-]{28,}` e indirizzi email), link-lint, i18n-parity. Chiudere con `--update-manifest`
  (0.12.0).

### t16 — Skill in ingresso, scrittura: communication-principles, content-library, naming-strategist
- **id:** t16
- **files:** `os/skills/communication-principles/` `os/skills/content-library/` `os/skills/naming-strategist/` `tools/core/RENAMES` `tools/core/MANIFEST`
- **depends_on:** t15
- **criteri:** C1, C2, C3, C4, C6, C11, C12, C17
- **test-after.** Da `$SIB/communication`, `$SIB/content-library`, `$SIB/naming-strategist` come t15;
  content-library con i percorsi adattati al layout; la description lunghissima di naming-strategist
  ridotta al formato fissato, il resto spostato nel corpo. Frontmatter `ambito: scrittura`. Riga
  `communication communication-principles` in `RENAMES`. Gate come t15. Chiudere con
  `--update-manifest` (0.12.0).

### t17 — Skill in ingresso, strumenti: notebooklm-research e publish-to-drive riscritta
- **id:** t17
- **files:** `os/skills/notebooklm-research/` `os/skills/publish-to-drive/` `tools/core/RENAMES` `tools/core/MANIFEST`
- **depends_on:** t16
- **criteri:** C1, C2, C3, C4, C6, C11, C12, C17
- **test-after.** notebooklm-research da `$SIB/notebooklm` come t15. publish-to-drive **riscritta** a
  partire da `$PTD` per il modello di company-os: Drive è master delle zone operative, le zone
  git → Drive si pubblicano con `osctl publish`, ogni scrittura esterna segue
  `os/protocols/external-writes.md` (PREPARE → APPROVE → EXECUTE); si tiene il cancello di privacy
  fail-closed (🔴 mai pubblicato, nel dubbio non si pubblica); si tolgono i rimandi a sezioni del
  `CLAUDE.md` di un altro repo, a `local/out/`, al nome di un repo pubblico, alla variabile d'ambiente
  della cartella vetrina e al codice interno "E6". Frontmatter `ambito: strumenti`. Riga
  `notebooklm notebooklm-research` in `RENAMES` (`publish-to-drive` non cambia nome). Gate come t15,
  più `ls -d os/skills/*/ | wc -l` = 32. Chiudere con `--update-manifest` (0.12.0).

### t18 — Controllo e indice bloccanti su tutte le skill; SKILLS.md generato
- **id:** t18
- **files:** `.github/workflows/audit.yml` `os/skills/SKILLS.md` `os/skills/SKILLS.en.md` `tools/core/MANIFEST`
- **depends_on:** t17
- **criteri:** C2, C3, C4, C10, C12, C16
- **test-after.** In `audit.yml` il passo di t7 diventa `python3 scripts/audit/skill-check.py` (tutti i
  controlli, bloccante) e si aggiunge "Indice delle skill (blocca se non rigenerato)" con
  `python3 tools/core/skills-index.py --check`; commento di testa aggiornato. Indici rigenerati con
  `python3 tools/core/skills-index.py` (32 voci per ambito, IT ed EN). Se il controllo completo
  segnala una skill, la si corregge qui e si rigenera il MANIFEST (0.12.0). Prove di forza in una
  copia temporanea del repo, annotate nel riepilogo: C3 a–d e C4 a–d → il passo esce ≠ 0 nominando la
  skill; description cambiata o skill valida aggiunta senza rigenerare → `--check` dell'indice ≠ 0,
  dopo la rigenerazione 0.

### t19 — Changelog 0.13.0 e MANIFEST alla nuova versione (gate finale)
- **id:** t19
- **files:** `system/CHANGELOG.md` `system/CHANGELOG.en.md` `tools/core/MANIFEST`
- **depends_on:** t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12, t13, t14, t15, t16, t17, t18
- **criteri:** C1–C17 (gate di tutti), in particolare C7, C15, C16, C17
- **test-after.** Voce in cima `## [0.13.0] — feat: …` IT ed EN con righe `feat(skills)` (versione unica
  delle 22, 8 in ingresso, frontmatter IT/EN con ambito, nomi inglesi), `feat(core)` (mappa dei
  rinomini nel pull, generatore dell'indice), `feat(hooks)` (link-skills e gancio SessionStart),
  `feat(audit)` (skill-check bloccante, indice controllato), `change(kernel)` (skill di base
  `context-search`), più la nota di migrazione per le istanze: il pull notturno usa già il `sync.py`
  scaricato (un pull a mano va fatto col `sync.py` nuovo, altrimenti i file locali restano nelle
  vecchie cartelle); rilanciare `python3 tools/hooks/link-hook.py` per il gancio SessionStart e
  `python3 tools/hooks/link-skills.py`; aggiungere `.claude/skills/` al `.gitignore` dell'istanza;
  aggiornare la propria copia di `core-sync.yml` (indice e controllo); rigenerare
  `os/skills/SKILLS.md`; sistemare a mano i riferimenti locali elencati dal pull; i sistemi esterni che
  chiamano la skill di base con il vecchio nome vanno allineati (formulato in modo generico, nessuno
  strumento privato nominato). Le voci vecchie del changelog non si riscrivono. Ultimo passo:
  `python3 tools/core/sync.py --update-manifest` (0.13.0). Gate, ognuno annotato nel riepilogo: tutti i
  passi bloccanti di `audit.yml`; C1 (32 cartelle, nessuna personal-todo/system-admin,
  `find os/skills -mindepth 3 -name SKILL.md` vuoto); C5 (i due `git grep` del criterio per ogni chiave
  di `RENAMES`; gancio che nomina `context-search`); C7 da capo a fondo (`git archive a1753f3` in
  `OLD`, istanza finta, pull da `OLD`, file locali e skill `demo`, pull dal master con `--dry-run` poi
  reale, `cmp`, sha256 dei file locali, `--check`, secondo pull vuoto, `git status --porcelain`
  vuoto); C8/C10 nella stessa istanza (helper due volte, `find .claude/skills -xtype l` vuoto,
  indice con `demo`); C16 prove di forza in una copia (pull che ignora la mappa, helper che non collega
  le locali) → almeno un test fallisce; C17 (i greps del criterio su `os/skills/`, `RENAMES`,
  `tools/hooks/`, script nuovi, voce di changelog). Commit
  `feat: one version per skill, bilingual frontmatter and English names (0.13.0)`.

## Rimandato (non sono task)

- Riga "Skill di base" negli `AGENT.md` e valutazione di `system-admin` (fase 4, C14).
- `ambito` sotto `metadata:`: solo se la verifica di t5 mostra che Claude Code rifiuta il campo.
- Migrazione effettiva delle istanze e allineamento dei consumatori esterni del vecchio nome della
  skill di base (fuori da questa fase, li fa Andrea).
- Un controllo dei riferimenti locali ai vecchi nomi nella CI delle istanze (il pull li segnala già).

## Domande per Andrea

> Risposte: tutte confermate come raccomandato, tabelle A e B comprese (Andrea, 2026-12-04, "Tutte come consigli").

> Risposte: da registrare qui prima dell'esecuzione, insieme all'approvazione delle tabelle A e B.

1. **Tre nomi della tabella B corretti rispetto alla proposta.** `fatture-in-cloud-invoicing` contiene il
   token italiano `fatture` (C2) e, come `outbound-abm-outreach` e `b2b-saas-strategy`, contiene il
   vecchio nome intero tra trattini: `git grep -w` di C5 lo troverebbe per sempre nel MANIFEST e nei
   percorsi. Proposta: `invoicing-sync`, `account-based-outreach`, `saas-business-strategy`.
   Consiglio: approvare questi tre.
2. **Nome dello strumento da solo o nome descrittivo?** Per `clickup` e `notebooklm` si potrebbe
   tenere il nome dello strumento (meno rinomine). Consiglio: nomi descrittivi
   (`clickup-task-sync`, `notebooklm-research`), coerenti con `qonto-banking`, `stripe-payments`,
   `gmail-reading`.
3. **Ambito di `pricing-strategy`: finanza o vendite?** La usano Product, Finance e Sales; il pricing
   ufficiale vive in `vault/finance/`. Consiglio: `finanza`.
4. **Reference di `business-writing` solo in inglese.** C11 vuole il gemello per ogni `.md` e niente
   esenzioni: le tre guide di stile inglesi diventano `.en.md` e ricevono un `.md` italiano riscritto
   per l'italiano; le tre esenzioni spariscono. Consiglio: sì.
5. **Pull notturno e link.** Il pull gira su GitHub e non può creare link sulla macchina di nessuno:
   nel workflow l'helper gira solo come controllo (`--check`), i link li crea il gancio SessionStart
   (più `/admin setup`); lo stesso workflow rigenera l'indice dell'istanza, così il link-lint
   dell'istanza non si rompe sui percorsi rinominati. Per questo il generatore sta in `tools/core/`
   (distribuito), non in `scripts/audit/`. Consiglio: sì.
6. **Dove vanno le parti fuse (M).** I blocchi presi dall'altro template vanno in `references/`
   richiamati dal corpo (decisione 8, C12); le sostituzioni di singoli termini si fanno nel punto.
   Consiglio: sì.
7. **Formato della description.** Una riga tra doppi apici `"IT: … EN: …"`, 300–480 caratteri per
   lingua: si analizza senza PyYAML, il generatore la divide per lingua, il controllo distingue una
   description monolingue. Consiglio: sì.
8. **Un solo guardrail `skill-check.py`** al posto di uno solo per il frontmatter: copre frontmatter,
   completezza dei file interni e vecchi nomi, con selftest; bloccante sui vecchi nomi da t7 e su tutto
   da t18. Consiglio: sì.
