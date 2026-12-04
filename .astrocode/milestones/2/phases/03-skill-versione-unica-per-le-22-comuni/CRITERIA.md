# Criteri di successo — Fase 3: una versione unica di ogni skill, frontmatter, ambito e nomi inglesi

Criteri pre-registrati prima di qualsiasi piano, derivati dall'obiettivo della fase, da
`CONTEXT.md` (decisioni 1–13, vincolanti) e dal canone (`PROJECT.md`, `CONVENTIONS.md`, ADR-003,
ADR-006, ADR-008, ADR-011, ADR-012, ADR-013).

Convenzioni usate sotto (tutti i comandi partono dalla radice del repo, percorsi relativi):
- `MASTER` è la radice di company-os. `BASE` è lo stato prima della fase: il commit `a1753f3`
  (registrazione dell'ADR-013, prima di ogni esecuzione), con `git show a1753f3:tools/core/MANIFEST`
  che dice `# version 0.12.0`. `OLD` è una copia di `BASE` estratta in una cartella temporanea
  (`git archive a1753f3 | tar -x -C "$OLD"`).
- `INST` è un'istanza finta in una cartella temporanea (`mktemp -d`, `git init`, un `CLAUDE.md`
  d'istanza qualsiasi). "Pull" significa `python3 "$MASTER/tools/core/sync.py" --root "$INST" --from <sorgente>`.
- "Nomi d'origine" sono i 32 nomi da cui la fase parte: i 24 di `BASE` (`admin-controllo`,
  `agent-creator`, `audit-compliance`, `business-analysis`, `clickup`, `customer-success`, `erp`,
  `fatture-in-cloud`, `financial-import`, `gmail`, `investor-relations`, `operating-rhythm`,
  `opportunity-management`, `outbound-abm`, `partner-onboarding`, `presentations`, `pricing`,
  `qa-testing`, `qonto`, `ricerca-contesto`, `skill-creator`, `spreadsheets`, `stripe`, `writing`)
  più gli 8 in ingresso (`analysis`, `b2b-saas`, `communication`, `content-library`, `data-metrics`,
  `naming-strategist`, `notebooklm`, `publish-to-drive`).
- `MAP` è la mappa dei rinomini vecchio nome → nuovo nome (decisione 13): il file del core che il
  pull legge per spostare le cartelle. Se non ce n'è esattamente uno, i criteri che la usano
  falliscono. "Vecchi nomi" sono le chiavi di `MAP`.
- `LINKER` è l'helper di caricamento della decisione 5 (atteso in `tools/hooks/`, invocato come lo
  scrive `os/agents/admin/commands/setup.md`).
- "Skill del core" è ogni cartella `os/skills/<nome>/` con un `SKILL.md`.

### C1 [core] — Il template ha esattamente una cartella per skill: le 32 attese, nessun doppione, personal-todo e system-admin assenti
- **Observe:** `ls -d os/skills/*/` → esattamente 32 cartelle, ognuna con `SKILL.md`; nessun `SKILL.md`
  sotto `os/skills/` più in profondità di un livello (`find os/skills -mindepth 3 -name SKILL.md` →
  vuoto, l'ambito non è una sottocartella). Applicando `MAP` (o l'identità per un nome che non
  cambia) ai 32 nomi d'origine si ottengono 32 nomi distinti, che coincidono uno a uno con le cartelle
  presenti: nessuna cartella senza origine, nessuna origine senza cartella. Nessuna chiave di `MAP`
  esiste ancora come cartella in `os/skills/`. Nessuna cartella, `name` o `description` corrisponde a
  `personal-todo` o `system-admin` (né sotto il vecchio nome né sotto un nome nuovo: leggere le
  `description` per escludere una lista personale di cose da fare o una skill di amministrazione di
  sistema). Due skill diverse non hanno lo stesso `name` e nessuna coppia ha corpo identico o quasi
  (es. `diff -q` tra i `SKILL.md`).
- **Cheap:** `test "$(ls -d os/skills/*/ | wc -l | tr -d ' ')" = 32`
- **Files:** `os/skills/` `tools/core/`
- **Fails if:** ne mancano o ne avanzano (es. 31 perché `publish-to-drive` o `operating-rhythm` non
  c'è, 33 perché una skill comune sopravvive con due nomi o una versione dell'altro template entra
  accanto a quella di company-os); `personal-todo` o `system-admin` entrano anche rinominate; le skill
  sono raggruppate in sottocartelle per ambito.

### C2 [core] — Ogni nome di skill è inglese, in kebab-case, esplicativo, valido per Claude Code e uguale al name del frontmatter, in IT e in EN
- **Observe:** per ogni `os/skills/<d>/`: `SKILL.md` e `SKILL.en.md` iniziano con un frontmatter YAML
  che si analizza (`python3 -c` con `yaml.safe_load` o parser equivalente se PyYAML manca, gestendo
  i due punti dentro la description) e ha `name` == `<d>` in entrambi i file. `<d>` rispetta
  `^[a-z0-9]+(-[a-z0-9]+)*$`, è lungo al massimo 64 caratteri e non contiene `claude` né `anthropic`.
  Nessun nome contiene parole italiane (in particolare nessun token dei vecchi nomi italiani:
  `controllo`, `ricerca`, `contesto`, `fatture`); letti uno per uno, i nomi dicono cosa fa la skill
  (non una sigla o un nome generico come `misc`, `tools`, `skill1`). `name`, `description` e
  `ambito` sono identici tra `SKILL.md` e `SKILL.en.md` (decisione 4).
- **Files:** `os/skills/`
- **Fails if:** una cartella e il suo `name` differiscono (anche solo in EN); un frontmatter non si
  analizza (es. description con `: ` non quotata) e Claude Code non caricherebbe la skill; resta un
  nome italiano o non esplicativo; i frontmatter IT ed EN divergono.

### C3 [core] — Ogni description contiene il testo intero in italiano e in inglese entro 1024 caratteri, e la CI lo fa rispettare
- **Observe:** per ogni skill del core la `description` di `SKILL.md` contiene due testi completi, uno
  in italiano e uno in inglese, ognuno che dice cosa fa la skill e quando usarla (non solo le frasi
  d'innesco); lunghezza totale ≤ 1024 caratteri (misurata sul valore analizzato del YAML).
  Prova bloccante: in una copia temporanea del repo, per una skill qualsiasi, (a) portare la
  description a 1025 caratteri, (b) togliere la parte inglese, (c) togliere la parte italiana,
  (d) togliere la `description` → in ognuno dei quattro casi almeno un passo bloccante di
  `.github/workflows/audit.yml` esce ≠ 0 e l'output nomina la skill; sul repo intatto gli stessi passi
  escono 0.
- **Files:** `os/skills/` `scripts/audit/` `.github/workflows/audit.yml`
- **Fails if:** una description è in una sola lingua, ha una lingua ridotta a parole chiave o supera
  1024 caratteri; il controllo sta solo in un passo informativo (`|| true`) o non distingue una
  description monolingue; la CI passa su uno dei quattro casi corrotti.

### C4 [core] — Ogni skill del core ha un ambito della lista chiusa di 8 valori, e la CI blocca un valore sbagliato o mancante
- **Observe:** per ogni skill del core `ambito` ∈ {`scrittura`, `organizzazione`, `sistema`, `vendite`,
  `finanza`, `prodotto-dati`, `compliance`, `strumenti`}, uguale in `SKILL.md` e `SKILL.en.md`. Prova
  bloccante in una copia temporanea del repo: (a) `ambito: marketing`, (b) `ambito` tolto,
  (c) `ambito: Vendite` (maiuscola), (d) `ambito` vuoto → in ogni caso almeno un passo bloccante di
  `.github/workflows/audit.yml` esce ≠ 0 nominando la skill; sul repo intatto esce 0.
- **Files:** `os/skills/` `scripts/audit/` `.github/workflows/audit.yml`
- **Fails if:** una skill ha un ambito fuori lista o assente; la lista nel controllo differisce dagli 8
  valori della decisione 3 (un valore in più o in meno); il controllo non è bloccante o ignora il
  campo mancante.

### C5 [core] — Nessun riferimento a un vecchio nome di skill resta nel repo, fuori dalla mappa dei rinomini
- **Observe:** per ogni chiave `<old>` di `MAP`, sui file tracciati (`git ls-files`) esclusi solo il
  file di `MAP`, `system/CHANGELOG.md`, `system/CHANGELOG.en.md`, `system/wiki/` e `.astrocode/`:
  `git grep -nE "skills/<old>([/\`'\") ]|$)"` → nessun risultato; per i vecchi nomi composti (con
  trattino) anche `git grep -nw "<old>"` → nessun risultato. Questo copre agenti (`AGENT.md`,
  `AGENT.en.md`, `commands/`), comandi, protocolli, kernel IT/EN, `tools/hooks/`, `tools/rag/`,
  `scripts/audit/` (test e fixture compresi: un test di migrazione prende i vecchi nomi dalla mappa),
  export, indici `SKILLS.md`/`SKILLS.en.md`, `AGENTS*.md`, `config/*.example.yaml`, `CLAUDE.md`,
  `ARCHITECTURE.md`, README. Il MANIFEST non elenca percorsi sotto un vecchio nome. Comportamento: il
  gancio del core lanciato come in fase 2 (`echo '{"hook_event_name":"UserPromptSubmit","prompt":"ciao"}' | tools/hooks/supervisor.sh`
  senza config) → exit 0 e nomina la skill di base con il suo nome nuovo, non `ricerca-contesto`; il
  kernel IT/EN nomina la stessa skill con lo stesso nome nuovo, e il percorso che indica esiste.
  `python3 scripts/audit/link-lint.py --strict` → exit 0.
- **Files:** `os/` `tools/` `scripts/audit/` `CLAUDE.md` `ARCHITECTURE.md` `config/` `tools/core/MANIFEST`
- **Fails if:** un agente, comando, protocollo, il kernel, il gancio, un test o un indice punta ancora a
  `os/skills/<old>/` o nomina `ricerca-contesto`/`admin-controllo`/`fatture-in-cloud` come skill; il
  gancio stampa il vecchio nome; un riferimento punta a una cartella che non esiste più.

### C6 [core] — La mappa dei rinomini copre ogni skill rinominata ed è coerente con le cartelle
- **Observe:** leggere `MAP`: ogni coppia ha chiave = un nome d'origine e valore = una cartella
  esistente in `os/skills/`; ogni nome d'origine il cui nome attuale è diverso (compresi gli 8 in
  ingresso se rinominati, in particolare `publish-to-drive`, che vive in alcune istanze) è una chiave;
  nessuna chiave compare due volte; nessun valore è anche una chiave (niente catene o cicli); nessuna
  chiave esiste come cartella. Il file di `MAP` è nel MANIFEST con sha256 uguale al file, quindi arriva
  alle istanze con il pull.
- **Files:** `tools/core/` `tools/core/MANIFEST` `os/skills/`
- **Fails if:** una skill rinominata manca dalla mappa (la sua cartella resterebbe orfana in
  un'istanza); un valore punta a una cartella inesistente; la mappa non è distribuita dal core.

### C7 [core] — Il pull migra un'istanza con le skill sotto i vecchi nomi: sposta le cartelle, segnala i riferimenti locali senza toccarli, ed è idempotente
- **Observe:** creare `INST` e fare il pull da `OLD` → `INST` ha le 24 skill di `BASE` sotto i vecchi nomi.
  Aggiungere in `INST`: un file locale non del core dentro una cartella da rinominare (es.
  `os/skills/admin-controllo/note-locali.md`), una skill locale `os/local/skills/demo/SKILL.md` e un
  file locale (es. il `CLAUDE.md` d'istanza e `os/local/regole.md`) che citano `os/skills/ricerca-contesto/SKILL.md`
  e `admin-controllo`; annotare i loro sha256 e committare. Fare il pull da `MASTER` → exit 0;
  nessuna cartella con un vecchio nome resta in `INST/os/skills/`; ogni skill del core di `MASTER` è
  in `INST` sotto il nome nuovo con file identici (`cmp`); il file locale non del core è stato portato
  nella cartella col nome nuovo (o è segnalato in modo esplicito, mai cancellato in silenzio);
  l'output o il report del pull (`--report`) elenca i file locali che citano vecchi nomi, con il file
  e il vecchio nome; quei file hanno lo stesso sha256 di prima. `python3 "$MASTER/tools/core/sync.py" --root "$INST" --check`
  → exit 0. Un secondo pull da `MASTER` → exit 0, nessun file aggiunto, aggiornato, spostato o
  rimosso, `git status --porcelain` vuoto dopo il commit del primo pull. Lo stesso esito con
  `--dry-run` sul primo pull: elenca gli spostamenti senza scrivere nulla.
- **Files:** `tools/core/sync.py` `tools/core/` `tools/core/MANIFEST` `.github/workflows/core-sync.yml`
- **Fails if:** il pull lascia le vecchie cartelle accanto alle nuove (doppioni) o le cancella
  portando via file locali; modifica un file locale per correggere un riferimento; non segnala i
  riferimenti locali; il secondo pull riscrive o rimuove qualcosa; `--check` fallisce dopo la
  migrazione; `--dry-run` scrive.

### C8 [core] — L'helper di caricamento rende ogni skill caricabile da .claude/skills, è idempotente e resta dell'istanza
- **Observe:** in `INST` migrata (C7), con la skill locale `os/local/skills/demo/`, lanciare `LINKER`
  come lo scrive `setup.md` → exit 0; per ogni cartella di `os/skills/*/` e `os/local/skills/*/`
  esiste `.claude/skills/<nome>/SKILL.md` che si apre (`test -f` segue il link) con contenuto identico
  alla sorgente (`cmp`), e nessun altro elemento in `.claude/skills/`. Lanciarlo una seconda volta →
  exit 0, stesso elenco, nessun errore né duplicato. Poi rinominare/rimuovere una skill (es. togliere
  `os/local/skills/demo/`) e rilanciare → nessun link rotto in `.claude/skills/`
  (`find .claude/skills -xtype l` → vuoto). Un `.claude/skills/<propria>/` già presente e non creato
  dall'helper resta intatto. Il link punta a un percorso relativo o dell'istanza, non a un percorso
  personale. `grep -c '\.claude/' tools/core/MANIFEST` → 0, `git ls-files .claude/skills` su `MASTER`
  → vuoto, e dopo un pull successivo `--check` in `INST` resta exit 0. `setup.md` e `setup.en.md`
  hanno il passo che lancia l'helper, e il pull notturno (`.github/workflows/core-sync.yml` o il pull
  stesso) lo lancia dopo l'aggiornamento.
- **Files:** `tools/hooks/` `os/agents/admin/commands/setup.md` `os/agents/admin/commands/setup.en.md` `.github/workflows/core-sync.yml` `tools/core/MANIFEST` `tools/core/sync.py`
- **Fails if:** una skill del core o locale non ha la sua voce in `.claude/skills/`; il link punta a un
  file inesistente o a un percorso assoluto della macchina; la seconda esecuzione fallisce o duplica;
  dopo una rinomina restano link rotti; l'helper cancella voci che non ha creato; `.claude/` entra nel
  MANIFEST o nel repo; setup o il pull notturno non lo lanciano.

### C9 [edge] — Dove i link non si possono creare, l'helper copia
- **Observe:** leggere `LINKER`: ha un ramo di copia quando la creazione del link fallisce o il sistema
  è Windows. Se il ramo è forzabile (opzione o variabile d'ambiente documentata, o simulando il
  fallimento di `os.symlink` in un test), eseguirlo in `INST` → `.claude/skills/<nome>/SKILL.md` sono
  file normali identici alla sorgente, e una seconda esecuzione li aggiorna se la sorgente cambia.
- **Files:** `tools/hooks/`
- **Fails if:** senza link l'helper esce con errore o lascia `.claude/skills/` vuoto; le copie non si
  aggiornano.

### C10 [core] — L'indice SKILLS.md è generato dal frontmatter, la CI blocca un indice vecchio, e resta fuori dal MANIFEST
- **Observe:** lanciare il generatore dell'indice (lo script indicato in `os/skills/SKILLS.md` o nella CI)
  su `MASTER` → `git diff --exit-code os/skills/SKILLS.md os/skills/SKILLS.en.md` → exit 0 (l'indice
  committato è quello generato). L'indice elenca ognuna delle 32 skill una sola volta, con `name`,
  `ambito` e la description nella lingua del file, ordinate o raggruppate per `ambito`. In una copia
  temporanea del repo cambiare la `description` di una skill o aggiungere una skill valida senza
  rigenerare → un passo bloccante di `.github/workflows/audit.yml` esce ≠ 0; rigenerare → exit 0. In
  `INST` (C7) con `os/local/skills/demo/` → il generatore produce un indice che elenca anche `demo`.
  `os/skills/SKILLS.md` e `SKILLS.en.md` non sono nel MANIFEST e un pull non li sovrascrive.
- **Files:** `os/skills/SKILLS.md` `os/skills/SKILLS.en.md` `scripts/audit/` `tools/` `.github/workflows/audit.yml` `tools/core/sync.py` `tools/core/MANIFEST`
- **Fails if:** l'indice è scritto a mano o differisce dal generato; manca una skill o ne elenca una
  vecchia; la CI non si accorge di un indice vecchio; nelle istanze le skill locali non compaiono;
  l'indice entra nel MANIFEST.

### C11 [core] — Ogni file di ogni skill ha il gemello inglese, e la parità è verde senza esenzioni nuove
- **Observe:** per ogni `.md` sotto `os/skills/<nome>/` (comprese `references/`, `commands/`, `assets/`)
  che non finisce in `.en.md` esiste il gemello `<file>.en.md`; in particolare le 8 skill in ingresso
  hanno `SKILL.en.md`. `python3 scripts/audit/i18n-parity.py --strict` → exit 0.
  `git diff a1753f3 -- scripts/audit/i18n-parity-allow.txt scripts/audit/link-lint-allow.txt` non
  aggiunge esenzioni per percorsi sotto `os/skills/`.
- **Files:** `os/skills/` `scripts/audit/i18n-parity.py` `scripts/audit/i18n-parity-allow.txt` `scripts/audit/link-lint-allow.txt`
- **Fails if:** una skill o un suo file interno è solo in italiano (o solo in inglese); la parità passa
  solo grazie a esenzioni aggiunte nella fase.

### C12 [core] — Le versioni scelte sono complete: i file interni seguono la versione scelta e le parti fuse sono raggiungibili
- **Observe:** per ogni skill del core ogni riferimento relativo scritto in `SKILL.md`/`SKILL.en.md` e
  nei file interni (`references/…`, `commands/…`, `assets/…`) apre un file che esiste
  (`python3 scripts/audit/link-lint.py --strict` → exit 0, più un controllo diretto dei percorsi
  citati in quelle cartelle). Nessun file sotto `os/skills/<nome>/references|commands|assets` è orfano
  (non citato da nessun file della skill). Per la skill che in `BASE` era `presentations` (13 file),
  il numero di file non scende sotto quello di `BASE` a meno che la tabella approvata (C13) dica di
  tenere l'altra versione con il motivo. Le skill fuse hanno le aggiunte dell'altra versione in
  `references/` (decisione 8) e il corpo di `SKILL.md` le richiama.
- **Files:** `os/skills/` `scripts/audit/link-lint.py`
- **Fails if:** una skill cita un file interno che non è stato portato; una fusione perde i file
  interni della base; le aggiunte fuse finiscono nel corpo invece che in `references/` o non sono
  richiamate.

### C13 [edge] — La tabella delle 22 scelte e quella dei nuovi nomi sono state approvate prima dell'esecuzione
- **Observe:** leggere `.astrocode/phases/03-skill-versione-unica-per-le-22-comuni/PLAN.md` (risposte
  registrate): c'è una tabella con le 22 skill comuni, per ognuna la scelta (company-os / altra /
  fusione) e il motivo, e una tabella vecchio nome → nuovo nome per tutte le skill; entrambe risultano
  approvate (risposta registrata). Il repo corrisponde: i nuovi nomi in `os/skills/` e in `MAP`
  coincidono con la tabella approvata.
- **Files:** `os/skills/` `tools/core/`
- **Fails if:** manca una delle due tabelle o l'approvazione; i nomi nel repo differiscono da quelli
  approvati; una delle 22 non ha scelta o motivo.

### C14 [edge] — Confine con la fase 4: niente riga "Skill di base" negli AGENT.md, solo i nomi aggiornati
- **Observe:** `grep -rniE 'skill di base|base skills?' os/agents/*/AGENT*.md` → nessun risultato.
  `git diff a1753f3 -- 'os/agents/*/AGENT.md' 'os/agents/*/AGENT.en.md'` → ogni riga cambiata è la
  sostituzione di un vecchio nome di skill con quello nuovo (nessun elenco di skill di base, nessun
  cambio di ruolo o di comandi). Nessun agente nuovo o rimosso; `system-admin` non diventa un agente.
- **Files:** `os/agents/`
- **Fails if:** un `AGENT.md` riceve la riga "Skill di base" o cambia oltre ai riferimenti rinominati;
  un `AGENT.md` cita ancora un vecchio nome (vedi C5).

### C15 [core] — MANIFEST, versione e changelog sono coerenti con un MINOR 0.13.0 e sync --check è verde
- **Observe:** la riga `# version` di `tools/core/MANIFEST` è `0.13.0` e coincide con la voce più
  recente di `system/CHANGELOG.md` e `system/CHANGELOG.en.md`, categoria `feat`; la voce IT ed EN
  descrive versione unica delle skill, skill in ingresso, frontmatter con ambito, rinomina con mappa,
  helper dei link e indice generato. Ogni file sotto `os/skills/<nome>/` (tranne gli indici esclusi)
  e il file di `MAP` sono nel MANIFEST con sha256 uguale a `shasum -a 256`; nessuna voce del
  MANIFEST punta a un file che non esiste. `python3 tools/core/sync.py --check` → exit 0.
- **Cheap:** `python3 tools/core/sync.py --check`
- **Files:** `tools/core/MANIFEST` `tools/core/sync.py` `system/CHANGELOG.md` `system/CHANGELOG.en.md`
- **Fails if:** versione diversa da 0.13.0 o diversa tra MANIFEST e changelog; bump PATCH o MAJOR;
  manca la voce EN; una skill nuova o la mappa mancano dal MANIFEST; restano voci con vecchi percorsi;
  `--check` fallisce.

### C16 [suite] [core] — I guardrail CI sono verdi e i test coprono frontmatter, ambito, mappa, helper e indice
- **Observe:** eseguire i passi bloccanti di `.github/workflows/audit.yml`: `bash scripts/audit/secret-scan.sh`,
  `python3 scripts/audit/link-lint.py --strict`, `python3 scripts/audit/ledger-check.py`,
  `python3 -m unittest discover -s scripts/audit/tests`, `python3 scripts/audit/convention-check.py --strict`,
  `python3 scripts/audit/i18n-parity.py --strict`, `python3 tools/core/sync.py --check`, più ogni passo
  bloccante nuovo della fase → tutti exit 0. Tra i test eseguiti ce ne sono che esercitano il controllo
  del frontmatter (ambito fuori lista, description lunga o monolingue), il pull con la mappa (sposta,
  segnala, non modifica, idempotente), l'helper dei link e il generatore dell'indice. Prova di forza in
  una copia temporanea: far sì che il pull ignori la mappa → almeno un test fallisce; far modificare
  all'helper un file non suo o non creare il link di una skill locale → almeno un test fallisce.
- **Files:** `.github/workflows/audit.yml` `scripts/audit/` `tools/core/sync.py` `tools/hooks/`
- **Fails if:** un passo bloccante esce ≠ 0; i nuovi guardrail non hanno selftest (CONVENTIONS); i test
  passano con un pull che ignora la mappa o con un helper rotto.

### C17 [core] — Il repo pubblico non contiene nomi d'istanza, d'azienda, clienti, percorsi personali o strumenti privati, anche nelle skill in ingresso
- **Observe:** `bash scripts/audit/secret-scan.sh` → exit 0. Su `os/skills/`, `MAP`, `tools/hooks/`, gli
  script nuovi e la voce del changelog IT/EN:
  `grep -rnE '/Users/|/home/|C:\\\\Users|~/\.claude/skills|caveman' <file>` → nessun risultato;
  `grep -rnoE '[A-Za-z0-9_-]{28,}' os/skills/` → nessun identificativo reale (ID di cartelle Drive,
  liste/spazi ClickUp, portali HubSpot, documenti); `grep -rnoE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+' os/skills/`
  → solo indirizzi d'esempio (`example.com`/segnaposto). Leggendo le 8 skill in ingresso (in
  particolare `publish-to-drive`) e le parti fuse dall'altro template: nessun nome di azienda reale, di
  cliente, di persona, di istanza privata, del repo dell'altro template o di uno strumento privato
  (monitor delle sessioni, assistenti personali); al loro posto segnaposto generici (`{company}`,
  `{cliente}`) o la config dell'istanza.
- **Files:** `os/skills/` `tools/core/` `tools/hooks/` `system/CHANGELOG.md` `system/CHANGELOG.en.md` `scripts/audit/secret-scan.sh`
- **Fails if:** una skill in ingresso porta un nome d'azienda, un cliente, un ID Drive reale, un'email
  reale, un percorso personale o il nome di un'istanza; la mappa o il changelog nominano strumenti
  privati o istanze.
