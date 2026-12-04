# Criteri di successo — Fase 1: distribuzione del core

Criteri pre-registrati prima di qualsiasi piano, derivati dall'obiettivo della fase, da
`CONTEXT.md` (decisioni 1–8) e dal canone (`PROJECT.md`, `CONVENTIONS.md`, ADR-004…ADR-008).

Convenzioni usate sotto:
- `SYNC` è lo strumento di sync del core distribuito da company-os (`sync.py`), individuato con
  `find . -name sync.py -not -path '*/.git/*'`. Se ce n'è più
  di uno, o nessuno, il criterio che lo usa fallisce.
- `MASTER` è la radice di company-os; `INST` è un'istanza finta creata in una cartella temporanea
  (`mktemp -d`), che contiene solo ciò che il criterio dice di metterci.
- "Il core" è l'insieme dei file elencati nel manifest del core di company-os: deve comprendere il
  modulo RAG, `os/agents/`, `os/skills/`, `os/protocols/` e il file delle regole comuni del kernel.

### C1 [core] — company-os è l'unico master del core, RAG compreso, e il suo manifest combacia con i file
- **Observe:** in `MASTER` lanciare `python3 SYNC --check` → exit 0. Leggere il manifest del core prodotto
  da company-os: elenca file del modulo RAG (codice e README), di `os/agents/`, di `os/skills/`, di
  `os/protocols/` e il file delle regole comuni del kernel; per ogni voce, lo sha256 calcolato a mano
  (`shasum -a 256`) coincide con quello registrato. Il profilo RAG del template (`config/rag-profile.json`
  o il suo `.example` versionato) dichiara company-os master (`"master": true`). In una copia di
  `MASTER` in cartella temporanea, `python3 SYNC --update-manifest` dopo una modifica a un file del core
  rigenera il manifest e il successivo `--check` torna exit 0. In `INST` (istanza non master, creata come
  in C2), `python3 SYNC --update-manifest` esce con codice ≠ 0 e non modifica il manifest dell'istanza.
- **Files:** `os/agents/` `os/skills/` `os/protocols/` `config/` `scripts/` `tools/`
- **Fails if:** il manifest non copre una delle aree del core (in particolare il RAG o il file del kernel);
  `--check` fallisce sul master stesso; uno sha256 registrato non corrisponde al file; il profilo del
  template non dichiara il master; un'istanza non master può riscrivere il proprio manifest e così
  "legittimare" modifiche locali.

### C2 [core] — Un pull da company-os in un'istanza riproduce il core esattamente e lascia l'istanza allineata
- **Observe:** creare `INST` vuota (solo `git init` e un `CLAUDE.md` d'istanza qualsiasi); lanciare il
  pull con il percorso locale `python3 SYNC --from "$MASTER"` eseguito dentro `INST` (o con l'opzione di
  destinazione che lo strumento documenta in `--help`). Poi: per ogni file del manifest del master,
  `cmp` tra `MASTER/<file>` e `INST/<file>` → identici, stesso percorso relativo; il manifest copiato
  in `INST` è identico a quello del master; `python3 SYNC --check` in `INST` → exit 0. Ripetere il pull
  una seconda volta → nessun file cambia (`find INST -newer <marker>` vuoto sotto i percorsi del core) e
  l'esito indica che non ci sono cambiamenti. Poi simulare una copia vecchia: in `INST` sovrascrivere
  due file del core e il manifest con contenuti di una versione precedente (o semplicemente alterarli),
  rilanciare il pull → i file tornano identici al master e l'output elenca i file cambiati.
- **Files:** `os/agents/` `os/skills/` `os/protocols/` `scripts/` `tools/` `CLAUDE.md`
- **Fails if:** un file del core manca, è in un percorso diverso da quello di company-os, o differisce
  anche di un byte; `--check` fallisce subito dopo un pull pulito; un secondo pull riscrive file
  identici o segnala cambiamenti inesistenti; un'istanza vecchia non viene riportata in linea; l'output
  non dice quali file sono cambiati (serve all'elenco della PR).

### C3 [core] — --check rileva la modifica a mano, la copia vecchia e il file mancante, e passa solo quando tutto combacia
- **Observe:** partendo da `INST` allineata (C2, `--check` exit 0), in copie separate: (a) aggiungere una
  riga a un file di `os/protocols/` e a un file del modulo RAG → `python3 SYNC --check` exit ≠ 0 e
  l'output nomina il file modificato; (b) sostituire in `INST` un file del core e il manifest con
  quelli di una versione precedente del core (o lasciare il manifest nuovo con un file vecchio) →
  exit ≠ 0; (c) cancellare un file del core → exit ≠ 0 e nomina il file; (d) modificare il file
  delle regole comuni del kernel → exit ≠ 0. Ripristinando con un pull (`--from "$MASTER"`) → exit 0.
- **Cheap:** `bash -c 'python3 "$(find . -name sync.py -not -path "./.git/*" | head -1)" --check'`
- **Files:** `os/` `scripts/` `tools/`
- **Fails if:** una qualsiasi delle quattro alterazioni lascia `--check` a exit 0; `--check` fallisce
  su un'istanza appena allineata; il messaggio non permette di capire quale file non combacia.

### C4 [core] — Il sync non tocca mai le varianti locali né il profilo e la configurazione dell'istanza
- **Observe:** in `INST` mettere, prima del pull: file sotto il percorso delle varianti locali
  dell'istanza (quello documentato dalla fase, es. `os/local/`) con un file che ha lo stesso nome
  relativo di un file del core; un `config/rag-profile.json` con `"master": false` e pattern propri;
  altri file in `config/` (es. `config/company.yaml`). Registrare gli sha256 di tutti. Lanciare il pull
  e poi `--check` → gli sha256 sono identici a prima, nessuno di quei file è cancellato o creato, e
  `--check` è exit 0 con quei file presenti e diversi dal master. Modificare poi un file sotto il
  percorso delle varianti locali → `--check` resta exit 0.
- **Files:** `config/` `os/` `scripts/` `tools/`
- **Fails if:** il pull sovrascrive, cancella o crea file nel percorso delle varianti locali o in
  `config/`; il profilo RAG dell'istanza viene rimpiazzato da quello del template (perdendo
  `"master": false` o i pattern); `--check` tratta una variante locale come una modifica al core.

### C5 [core] — Le regole comuni del kernel arrivano alle istanze in un file distribuito, e il CLAUDE.md dell'istanza resta suo
- **Observe:** leggere il file delle regole comuni del kernel in company-os (IT e gemello EN): contiene
  le regole comuni oggi nel `CLAUDE.md` (almeno le regole non negoziabili su zone/ACL, privacy tier,
  scritture esterne, un solo master per file, guardrail). Leggere `CLAUDE.md` di company-os: richiama
  quel file e non ne ripete il testo (le regole non negoziabili non compaiono due volte, una nel
  `CLAUDE.md` e una nel file del kernel). Comportamento: in `INST` con un `CLAUDE.md` d'istanza
  scritto a mano (nome azienda finto, una regola propria), registrare lo sha256, lanciare il pull →
  il file del kernel comune è in `INST`, identico al master, e il `CLAUDE.md` dell'istanza ha lo stesso
  sha256 di prima. Modificare il file del kernel comune in `INST` → `--check` exit ≠ 0 (C3d).
- **Files:** `CLAUDE.md` `os/`
- **Fails if:** le regole comuni restano solo dentro `CLAUDE.md` (che non si distribuisce); il
  `CLAUDE.md` del template duplica il file del kernel invece di richiamarlo; il pull riscrive o tocca
  il `CLAUDE.md` dell'istanza; il file del kernel non ha il gemello inglese.

### C6 [core] — Non esiste un percorso di push dal master verso le istanze
- **Observe:** in una copia temporanea di `MASTER`, lanciare `python3 SYNC --to <cartella temporanea
  vuota>` → exit ≠ 0 e la cartella di destinazione resta vuota (`find <dest> -type f` vuoto).
  `python3 SYNC --help` non elenca un'opzione di push e le opzioni disponibili sono il pull
  (`--from`), `--check` e `--update-manifest`. Nessuno script, comando `osctl` o workflow di company-os
  scrive file del core dentro un'altra repo (lettura di `.github/workflows/`, `tools/osctl/`,
  `scripts/`): l'unica direzione è l'istanza che tira.
- **Files:** `scripts/` `tools/` `.github/workflows/`
- **Fails if:** `--to` (o un equivalente con altro nome) copia ancora file verso un'altra cartella;
  company-os contiene un elenco di istanze o un workflow che le aggiorna dal master.

### C7 [core] — Il core ha una sola versione, uguale a quella corrente di company-os, e l'istanza sa quale ha ricevuto
- **Observe:** company-os ha un solo manifest del core (nessun manifest separato per RAG, agenti o
  skill); la versione che dichiara è uguale alla versione della voce più recente di
  `system/CHANGELOG.md` e di `system/CHANGELOG.en.md`. Dopo il pull di C2, la versione registrata in
  `INST` è la stessa e l'output del pull la riporta (serve al titolo "core vX.Y.Z" della PR). In una
  copia di `MASTER`, aggiungere in cima a `system/CHANGELOG.md` una voce con una versione nuova senza
  aggiornare il manifest → un controllo del repo (`--check` o un guardrail della CI) fallisce, oppure
  `--update-manifest` porta il manifest a quella versione.
- **Files:** `system/CHANGELOG.md` `system/CHANGELOG.en.md` `scripts/` `tools/`
- **Fails if:** esistono più manifest o più numeri di versione per aree diverse del core; la versione del
  manifest non coincide con quella del changelog; l'istanza non può dire quale versione del core ha.

### C8 [edge] — Il pull funziona anche da un URL, non solo da un percorso locale
- **Observe:** servire company-os in locale nella forma di URL che `python3 SYNC --help` documenta
  (es. `git clone --bare` e URL `file://`, oppure `python3 -m http.server` su `127.0.0.1` con
  l'archivio che il comando si aspetta) e lanciare in una `INST` vuota `python3 SYNC --from <URL>` →
  stesso risultato di C2 (file identici, `--check` exit 0), senza token né credenziali.
- **Files:** `scripts/` `tools/`
- **Fails if:** `--from` accetta solo percorsi locali; il pull da URL richiede un token; il risultato
  differisce da quello del pull da percorso locale.

### C9 [core] — export-template non riporta più il core dentro il template
- **Observe:** preparare un'istanza finta con un `config/export.yaml` (o la configurazione che
  `osctl export-template` richiede, partendo da `config/export.example.yaml`) puntata a una copia
  temporanea di company-os come destinazione; nell'istanza modificare un file del core (es. un file di
  `os/protocols/` e uno del modulo RAG) e un file non core. Lanciare `osctl export-template` in dry-run
  (default) → il piano non elenca nessun file del core tra quelli da copiare o sovrascrivere, mentre il
  file non core modificato compare. Se si esegue l'export con `--apply` sulla copia temporanea, i file
  del core della destinazione restano identici a prima.
- **Files:** `tools/osctl/` `config/export.example.yaml`
- **Fails if:** l'export copia nel template anche un solo file del core (agenti, skill, protocolli,
  modulo RAG, file del kernel comune); oppure smette di esportare anche ciò che non è core.

### C10 [core] — Il template porta a ogni istanza un workflow che tira il core ogni notte e a mano, apre la PR e la unisce da solo, più un --check a ogni push
- **Observe:** leggere i workflow in `.github/workflows/` di company-os (parsing YAML con
  `python3 -c 'import yaml…'` se disponibile, altrimenti lettura). Un workflow ha trigger `schedule`
  (cron giornaliero) e `workflow_dispatch`; scarica il core da company-os pubblico senza segreti oltre
  al `GITHUB_TOKEN` del repo; esegue il pull con le opzioni che `SYNC --help` documenta davvero;
  solo se ci sono cambiamenti crea un branch e apre una PR il cui titolo contiene la versione del core
  e il cui corpo elenca i file cambiati; abilita l'auto-merge sulla PR (che quindi si unisce solo a
  CI verde). Quando il pull non cambia nulla, il workflow non apre PR. Un workflow che gira su `push`
  (e sulle PR) esegue `SYNC --check` come passo bloccante. Simulare i passi shell del workflow di pull
  contro `INST` e un `MASTER` locale (sostituendo solo la sorgente remota) → con core cambiato i passi
  producono un diff non vuoto e l'elenco dei file; con core uguale non producono nulla da proporre.
  Il workflow è dentro ciò che l'istanza riceve dal template (non esclude sé stesso dal template e
  non contiene nomi d'istanza).
- **Files:** `.github/workflows/` `scripts/` `tools/`
- **Fails if:** manca uno dei due trigger; il workflow richiede un segreto o un PAT per leggere
  company-os; apre una PR anche senza cambiamenti; non abilita l'auto-merge o lo forza ignorando la
  CI; usa opzioni del sync che non esistono; la CI su push non esegue `--check` o lo esegue in modo
  non bloccante.

### C11 [suite] [core] — I guardrail CI di company-os sono verdi, compresi i selftest del sync
- **Observe:** dalla radice di company-os eseguire i passi bloccanti di `.github/workflows/audit.yml`
  così come il workflow li lancia: `scripts/audit/secret-scan.sh`, link-lint `--strict`,
  ledger-check, `python3 -m unittest discover -s scripts/audit/tests`, convention-check `--strict`,
  i18n-parity `--strict`, più il passo `--check` del core se il workflow lo contiene → tutti exit 0.
  Tra i test eseguiti ce ne sono che esercitano il sync del core (pull, `--check` su file alterato,
  varianti locali intatte) e falliscono se il sync viene rotto (prova: alterare temporaneamente in una
  copia la verifica sha256 del sync → almeno un test fallisce).
- **Files:** `.github/workflows/audit.yml` `scripts/audit/`
- **Fails if:** uno qualsiasi dei passi bloccanti esce ≠ 0; i test del sync non esistono, non girano
  in CI, o passano anche con un sync che non verifica gli hash.

### C12 [core] — Il repo pubblico non contiene nomi d'istanza, di clienti o percorsi personali
- **Observe:** `scripts/audit/secret-scan.sh` exit 0; una ricerca su tutti i file versionati toccati
  dalla fase (codice del sync e del RAG, manifest, workflow, profilo RAG del template, documentazione,
  changelog) per percorsi assoluti personali (`/Users/`, `/home/`, `C:\\Users`), nomi di repo d'istanza
  o organizzazioni GitHub diverse dall'origine pubblica di company-os → nessun risultato. Il profilo RAG
  del template contiene solo pattern generici del template, nessun pattern d'istanza.
- **Files:** `config/` `scripts/` `tools/` `.github/workflows/` `os/` `system/CHANGELOG.md`
- **Fails if:** compare un percorso personale, il nome di un'istanza privata o di un cliente, o un
  pattern del profilo RAG che viene da un'istanza reale.

### C13 [edge] — La distribuzione del core è documentata in IT ed EN e registrata nel changelog
- **Observe:** la voce più recente di `system/CHANGELOG.md` e `system/CHANGELOG.en.md` descrive la
  distribuzione del core (master in company-os, pull, `--check`, varianti locali, workflow notturno,
  rimozione di `--to`); la documentazione del sync (README del modulo o protocollo) esiste in IT ed EN
  e spiega a chi gestisce un'istanza come ricevere il core, dove mettere le varianti locali e cosa fa
  fallire `--check`. Seguendo solo quella documentazione si riesce a eseguire C2 e C4.
- **Files:** `system/CHANGELOG.md` `system/CHANGELOG.en.md` `os/protocols/`
- **Fails if:** manca la voce di changelog o il gemello inglese; la documentazione cita ancora `--to`
  o un master diverso da company-os; seguendo la documentazione il pull non riesce.
