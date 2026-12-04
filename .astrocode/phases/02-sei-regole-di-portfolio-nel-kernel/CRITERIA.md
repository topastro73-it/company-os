# Criteri di successo — Fase 2: sei regole di portfolio nel kernel

Criteri pre-registrati prima di qualsiasi piano, derivati dall'obiettivo della fase, da
`CONTEXT.md` (decisioni 1–9, vincolanti) e dal canone (`PROJECT.md`, `CONVENTIONS.md`, ADR-009,
ADR-010).

Convenzioni usate sotto (tutti i comandi partono dalla radice del repo):
- `MASTER` è la radice di company-os; `INST` è un'istanza finta in una cartella temporanea
  (`mktemp -d`, `git init`, un `CLAUDE.md` d'istanza qualsiasi), allineata con
  `python3 "$MASTER/tools/core/sync.py" --root "$INST" --from "$MASTER"`.
- `HOOK` è il gancio a ogni messaggio distribuito dal core (oggi atteso in `tools/hooks/`;
  individuato con `find tools/hooks -type f -name '*.sh'`). Se non ce n'è esattamente uno, i
  criteri che lo usano falliscono.
- "Il kernel" è `os/kernel/core.md` con il gemello `os/kernel/core.en.md`.
- "Senza config" significa: nessun `config/company.yaml` nell'istanza. "Config senza sezione"
  significa: un `config/company.yaml` valido (es. copia dell'esempio) da cui è tolta tutta la
  sezione `assistant:`.

### C1 [core] — Il kernel distribuito porta le sei regole, in IT e in EN, con le parti variabili lette dalla config
- **Observe:** leggere `os/kernel/core.md` e `os/kernel/core.en.md`. Ognuno contiene, come regole
  operative (non come esempi o note storiche): (1) supervisore a ogni messaggio, preso da
  `assistant.supervisor` con default `ceo`; (2) almeno una skill attiva a ogni interazione, con
  `ricerca-contesto` come skill di base; (3) dichiarazione di ruolo `: mondo-ruolo <slug>` legata a
  `assistant.role_marker`; (4) voce da `assistant.voice` (`normal` | `compact`) con la voce compatta
  descritta per intero; (5) ricerca nel contesto (RAG del repo, poi fonti di
  `assistant.context_sources`) prima di rispondere; (6) astro-code per il lavoro strutturato; più la
  riga di trasparenza con il campo `Skills`. Le stesse regole compaiono nei due file, nella stessa
  struttura di sezioni (stesso numero di sezioni e di regole numerate), con le chiavi di config
  scritte identiche. `python3 scripts/audit/i18n-parity.py --strict` → exit 0.
- **Files:** `os/kernel/core.md` `os/kernel/core.en.md` `scripts/audit/i18n-parity.py`
- **Fails if:** manca una delle sei regole o la riga di trasparenza in uno dei due file; una regola
  c'è solo in IT o solo in EN; il kernel scrive valori d'azienda come testo fisso (un nome di
  supervisore diverso dal default, una voce sempre compatta, un elenco di fonti esterne reali)
  invece di rimandare alle chiavi `assistant.*`; le regole stanno in un file diverso dal kernel
  distribuito (es. solo in `CLAUDE.md` o in un protocollo nuovo, opzione scartata da ADR-009).

### C2 [core] — Un pull porta in un'istanza il kernel nuovo, il gancio e la skill ricerca-contesto, e --check passa
- **Observe:** creare `INST` vuota e lanciare il pull da `MASTER` come in convenzioni → exit 0;
  l'output elenca tra i file cambiati il kernel IT/EN, il file del gancio sotto `tools/hooks/` e
  `os/skills/ricerca-contesto/SKILL.md` + `SKILL.en.md`. Per ognuno `cmp "$MASTER/<f>" "$INST/<f>"`
  → identici; il gancio in `INST` è eseguibile (`test -x`) o è invocabile con l'interprete che il
  collegamento documentato usa. `python3 "$MASTER/tools/core/sync.py" --root "$INST" --check` →
  exit 0. Poi aggiungere una riga al gancio in `INST` → `--check` exit ≠ 0 e l'output nomina il
  file del gancio; stessa prova sulla `SKILL.md` di `ricerca-contesto` → exit ≠ 0. Ripristinare con
  un nuovo pull → `--check` exit 0. Un secondo pull su `INST` allineata non riscrive nulla.
- **Cheap:** `python3 tools/core/sync.py --check`
- **Files:** `tools/core/sync.py` `tools/core/MANIFEST` `tools/hooks/` `os/kernel/` `os/skills/ricerca-contesto/`
- **Fails if:** il gancio o la skill non arrivano con il pull (radice `tools/hooks/` non aggiunta al
  core o file assente dal MANIFEST); un file arriva diverso dal master; `--check` non rileva una
  modifica locale al gancio o alla skill; il gancio arriva senza permesso di esecuzione e il
  collegamento lo invoca come eseguibile.

### C3 [core] — Il gancio ricorda supervisore, skill e riga finale leggendo la config, e usa i default quando la config manca
- **Observe:** in `INST` (C2), con `CLAUDE_PROJECT_DIR="$INST"` e cwd `INST`, passare sullo stdin un
  evento `UserPromptSubmit` come lo manda Claude Code
  (`echo '{"hook_event_name":"UserPromptSubmit","prompt":"che ore sono?"}' | <comando del gancio>`):
  (a) senza config → exit 0, stdout non vuoto che nomina il supervisore `ceo`, la skill
  `ricerca-contesto` e la riga finale con il campo `Skills`; (b) config senza sezione → stesso esito
  di (a); (c) config con `assistant: {supervisor: coo}` → exit 0 e l'output nomina `coo`, non `ceo`;
  (d) config con `language: en` (se il gancio è bilingue) o config valida qualsiasi → exit 0;
  (e) `config/company.yaml` malformato (YAML rotto, file vuoto, file binario) → exit 0 e promemoria
  con i default; (f) stdin vuoto (`< /dev/null`) → exit 0. In ogni caso stderr non contiene uno
  stack trace e il gancio termina in meno di 2 secondi.
- **Files:** `tools/hooks/` `config/company.example.yaml`
- **Fails if:** il gancio esce ≠ 0 in uno qualsiasi dei casi; con config mancante o rotta non stampa
  nulla o stampa un errore invece del promemoria; ignora `assistant.supervisor` (stampa sempre
  `ceo` o un nome fisso); non cita la skill `ricerca-contesto` o la riga finale; dipende da un file
  dell'istanza che il template non fornisce.

### C4 [core] — Il gancio non blocca mai un messaggio e non usa la rete
- **Observe:** ripetere i casi (a), (c), (e) di C3 in una sandbox senza rete: su macOS
  `sandbox-exec -p '(version 1)(allow default)(deny network*)' <comando del gancio>`, su Linux
  `unshare -rn <comando del gancio>` → exit 0 e stesso stdout del caso con rete. In tutti i casi di
  C3 l'exit code non è mai 2 e lo stdout non contiene un JSON di blocco
  (`"decision": "block"` o `"continue": false`); verificare con
  `... | python3 -c 'import sys,json; s=sys.stdin.read(); assert "\"block\"" not in s and "\"continue\": false" not in s'`.
  Rendere illeggibile la config (`chmod 000 config/company.yaml`) → exit 0.
- **Files:** `tools/hooks/`
- **Fails if:** senza rete il gancio fallisce, si blocca o cambia output; in un qualsiasi caso esce con
  codice 2 o emette una decisione di blocco; un errore di lettura della config si traduce in un
  messaggio bloccato (ADR-010: ricorda, non obbliga).

### C5 [core] — /admin setup collega il gancio in .claude/settings.json, che resta dell'istanza e fuori dal MANIFEST
- **Observe:** leggere `os/agents/admin/commands/setup.md` e `setup.en.md`: entrambi hanno un passo
  che registra il gancio del core come `UserPromptSubmit` in `.claude/settings.json` dell'istanza,
  conservando le chiavi e i ganci già presenti e senza duplicare il gancio se c'è già. Eseguire quel
  passo come scritto (o lo script che il passo richiama) in `INST` due volte: prima senza
  `.claude/settings.json`, poi con un `.claude/settings.json` che ha già una chiave propria e un altro
  gancio `UserPromptSubmit` → il file risultante è JSON valido
  (`python3 -m json.tool .claude/settings.json`), contiene il gancio del core una sola volta, conserva
  la chiave e il gancio preesistenti; il comando registrato, lanciato da `INST`, si comporta come in
  C3 (a). `grep -c '\.claude/' tools/core/MANIFEST` → 0; un pull successivo da `MASTER` lascia
  `.claude/settings.json` di `INST` con lo stesso sha256 e `--check` resta exit 0.
- **Files:** `os/agents/admin/commands/setup.md` `os/agents/admin/commands/setup.en.md` `tools/core/MANIFEST` `tools/core/sync.py` `tools/hooks/`
- **Fails if:** il passo manca in una lingua; il collegamento sovrascrive le impostazioni esistenti o
  duplica il gancio; il comando registrato punta a un percorso che nell'istanza non esiste o a un
  percorso assoluto personale; `.claude/settings.json` entra nel MANIFEST o viene toccato dal pull.

### C6 [core] — ricerca-contesto è una skill del core IT/EN e il comando di ricerca che prescrive gira davvero sul template
- **Observe:** leggere `os/skills/ricerca-contesto/SKILL.md` e `SKILL.en.md`: frontmatter YAML che si
  analizza (`python3 -c` con un parser minimale o lettura) con `name: ricerca-contesto` in entrambe le
  lingue, `description` e `ambito` non vuoti; i passi nell'ordine: ricerca nel RAG del repo, poi
  fonti di `assistant.context_sources` in sola lettura, citazione dei file trovati, dichiarazione
  nella riga finale. Copiare il comando di ricerca esattamente come la skill lo scrive (es. una
  chiamata a `python3 tools/rag/rag-search.py ...`) e lanciarlo dalla radice di company-os con una
  query su un termine presente nel template (es. `agenti` o `pricing`) → exit 0 e almeno un risultato
  che è un file del repo; lo stesso comando in `INST` (C2) → exit 0. Con
  `assistant.context_sources` assente la skill dice di saltare il passo delle fonti esterne.
- **Files:** `os/skills/ricerca-contesto/SKILL.md` `os/skills/ricerca-contesto/SKILL.en.md` `tools/rag/`
- **Fails if:** manca un campo del frontmatter o il nome cambia in EN; il comando documentato usa
  opzioni che `rag-search.py` non ha, un percorso inesistente o uno strumento esterno al core, ed
  esce ≠ 0 o non restituisce nulla su un termine presente; la skill permette di scrivere nelle fonti
  esterne; manca il passo di citazione o di dichiarazione nella riga finale.

### C7 [core] — Ogni messaggio va al supervisore senza eccezioni, e l'eccezione per le domande pure non esiste più
- **Observe:** nel kernel IT/EN la regola del supervisore dice che ogni messaggio, anche una domanda di
  una riga, è preso da `assistant.supervisor` (default `ceo`): domanda semplice → risponde lui nel
  suo ruolo senza subagenti; due o più competenze → lancia i subagenti e coordina. Il kernel dice in
  modo esplicito che l'eccezione "le domande pure hanno risposta diretta" non vale più.
  `grep -rniE 'domand[ae] pur[ae]|pure question' os/ CLAUDE.md tools/hooks/` → ogni occorrenza è la
  negazione esplicita dell'eccezione, nessun testo del core o del `CLAUDE.md` del template concede
  ancora la risposta diretta senza supervisore (nemmeno in un protocollo o in un `AGENT.md`). Il
  gancio (C3) produce il promemoria del supervisore anche per un prompt di una sola parola.
- **Files:** `os/kernel/core.md` `os/kernel/core.en.md` `os/` `CLAUDE.md` `tools/hooks/`
- **Fails if:** il kernel ammette risposte dirette senza supervisore per qualche classe di messaggi;
  non nega esplicitamente l'eccezione; il supervisore è un nome fisso e non la chiave di config; il
  supervisore lancia subagenti anche per la domanda semplice secondo il testo; un altro file del
  template contraddice la regola.

### C8 [core] — La riga di trasparenza ha campi fissi con Skills obbligatorio, Agents mai none e campi extra da config
- **Observe:** nel kernel IT/EN la riga finale ha i campi fissi `Model · Agents · Skills · Context ·
  RAG · Style` in quest'ordine; dice che `Skills` c'è sempre (almeno `ricerca-contesto` o la skill
  usata), che `Agents` non è mai `none` (almeno il supervisore), che un campo non usato vale `no`, che
  i valori devono essere veri, e che i campi opzionali (es. `Vault`, `Learnings`) si accendono solo da
  `assistant.transparency.extra_fields`. Un esempio di riga nel kernel rispetta queste regole (nessun
  `Agents: none`, `Skills` presente). Senza config i campi extra non compaiono.
- **Files:** `os/kernel/core.md` `os/kernel/core.en.md` `config/company.example.yaml`
- **Fails if:** manca il campo `Skills` o è facoltativo; `Agents` può essere `none`; `Vault` o
  `Learnings` sono campi fissi; i campi extra non dipendono dalla config; il formato differisce tra
  IT ed EN.

### C9 [core] — Voce e modelli per compito sono opzioni generiche, con default normal e senza dipendere da strumenti esterni
- **Observe:** nel kernel IT/EN: `assistant.voice` accetta `normal` | `compact`, default `normal`; la
  voce compatta è descritta per intero nel kernel (risposta prima, frasi brevi, fatti tecnici intatti,
  solo chat, prosa piena per avvisi, azioni irreversibili, bozze e domande) e non rimanda a una skill
  o a un file esterno al repo; `assistant.models` con `lookup`, `routine`, `critical` mappa i compiti
  sui modelli dei subagenti; la sessione principale la sceglie la persona e l'agente propone il
  cambio senza farlo; nessun router esterno. In `config/company.example.yaml` il valore di `voice` è
  `normal`. `grep -rniE 'caveman|~/\.claude/skills' os/kernel/ config/company.example.yaml tools/hooks/ os/skills/ricerca-contesto/`
  → nessun risultato.
- **Files:** `os/kernel/core.md` `os/kernel/core.en.md` `config/company.example.yaml` `tools/hooks/`
- **Fails if:** il default è `compact`; la voce compatta richiede una skill esterna o personale; i
  modelli sono scritti come nomi fissi nel kernel senza chiave di config; il kernel autorizza il
  cambio di modello della sessione principale senza l'ok della persona o cita un router esterno.

### C10 [core] — La dichiarazione di ruolo è opzionale e spenta di default
- **Observe:** nel kernel IT/EN la regola dice che con `assistant.role_marker: true` chi assume un ruolo
  esegue `: mondo-ruolo <slug>` come primo comando, e che con il valore di default (`false`) non lo fa;
  è descritta in modo generico (un monitor delle sessioni, senza nomi di strumenti). In
  `config/company.example.yaml` `role_marker` vale `false`. Il comando è innocuo:
  `bash -c ': mondo-ruolo ceo'` → exit 0, nessun output. Il gancio (C3) senza config non chiede di
  eseguire `mondo-ruolo`; se il gancio gestisce l'opzione, con `role_marker: true` lo ricorda.
- **Files:** `os/kernel/core.md` `os/kernel/core.en.md` `config/company.example.yaml` `tools/hooks/`
- **Fails if:** la dichiarazione è obbligatoria o accesa di default; il nome del comando non è
  `mondo-ruolo`; il kernel nomina il monitor di un'istanza o uno strumento privato; senza config il
  gancio chiede la dichiarazione di ruolo.

### C11 [core] — astro-code è una regola condizionale e il blocco di ac init resta fuori dal kernel
- **Observe:** nel kernel IT/EN la regola dice che il lavoro strutturato sul sistema passa da
  astro-code quando è installato (condizione esplicita), e non impone astro-code a un'istanza che non
  lo ha. Il kernel non contiene il blocco generato da `ac init` (le sezioni "The loop", "Rules that
  matter", "Invoking the commands" restano solo in `CLAUDE.md`): nessuna di queste intestazioni
  compare in `os/kernel/`.
- **Files:** `os/kernel/core.md` `os/kernel/core.en.md` `CLAUDE.md`
- **Fails if:** la regola è incondizionata; il blocco di `ac init` è copiato o spostato nel kernel;
  il `CLAUDE.md` del template perde il blocco astro-code.

### C12 [core] — La config d'esempio documenta la sezione assistant e un'istanza senza di essa funziona con i default
- **Observe:** `python3 -c 'import yaml,sys; d=yaml.safe_load(open("config/company.example.yaml")); a=d["assistant"]; print(sorted(a))'`
  (o un parser equivalente se PyYAML manca) → la sezione si analizza e contiene almeno `supervisor`,
  `voice`, `models` (`lookup`, `routine`, `critical`), `role_marker`, `context_sources`,
  `transparency.extra_fields`; ogni chiave ha un commento che ne spiega l'effetto; i valori d'esempio
  coincidono con i default del kernel (`ceo`, `normal`, `false`, nessuna fonte esterna reale).
  Comportamento: in `INST` con config senza sezione e poi senza config, il gancio (C3 a/b) dà i
  default e `python3 tools/core/sync.py --root "$INST" --check` resta exit 0.
- **Files:** `config/company.example.yaml` `os/kernel/core.md` `tools/hooks/`
- **Fails if:** la sezione non c'è, non si analizza o manca una chiave delle decisioni 2–7; un valore
  d'esempio contraddice il default del kernel; l'esempio contiene fonti esterne reali o percorsi
  personali; un'istanza senza sezione `assistant:` rompe il gancio o il sync.

### C13 [edge] — La riga "Skill di base" negli AGENT.md non è fatta qui (confine con la fase 4)
- **Observe:** `git diff --stat <commit di inizio fase>..HEAD -- os/agents/` (inizio fase = il commit
  dell'ADR-010, `b12525c`, o il primo commit della fase) → nessun `AGENT.md` / `AGENT.en.md` cambiato
  per aggiungere una riga di skill di base; `grep -rniE 'skill di base|base skills?' os/agents/*/AGENT*.md`
  → nessun risultato. Le sole modifiche ammesse in `os/agents/` sono quelle al comando di setup (C5).
- **Files:** `os/agents/`
- **Fails if:** un `AGENT.md` riceve la riga "Skill di base" o un elenco di skill di base, anticipando
  la fase 4.

### C14 [core] — MANIFEST, versione e changelog sono coerenti e la nuova versione è un MINOR
- **Observe:** la riga `# version` di `tools/core/MANIFEST` coincide con la voce più recente di
  `system/CHANGELOG.md` e di `system/CHANGELOG.en.md`; quella versione è un MINOR rispetto a `0.11.0`
  (cioè `0.12.0`) con categoria `feat`; la voce IT ed EN descrive kernel, gancio, skill
  `ricerca-contesto`, sezione `assistant:` e collegamento in setup. Il MANIFEST elenca il file del
  gancio sotto `tools/hooks/` e i due file di `os/skills/ricerca-contesto/`, con sha256 uguale a
  `shasum -a 256` dei file. `python3 tools/core/sync.py --check` → exit 0. `osctl export-template`
  in dry-run (come in fase 1, C9) non elenca `tools/hooks/` tra i file da copiare nel template.
- **Cheap:** `python3 tools/core/sync.py --check`
- **Files:** `tools/core/MANIFEST` `tools/core/sync.py` `system/CHANGELOG.md` `system/CHANGELOG.en.md` `tools/osctl/`
- **Fails if:** versione del MANIFEST diversa dal changelog; bump PATCH o MAJOR; manca la voce EN;
  il gancio o la skill mancano dal MANIFEST o hanno hash sbagliato; `--check` fallisce;
  export-template tratta `tools/hooks/` come file non core.

### C15 [suite] [core] — I guardrail CI sono verdi e i test coprono il gancio e la nuova radice del core
- **Observe:** dalla radice eseguire i passi bloccanti di `.github/workflows/audit.yml`:
  `bash scripts/audit/secret-scan.sh`, `python3 scripts/audit/link-lint.py --strict`,
  `python3 scripts/audit/ledger-check.py`, `python3 -m unittest discover -s scripts/audit/tests`,
  `python3 scripts/audit/convention-check.py --strict`, `python3 scripts/audit/i18n-parity.py --strict`,
  `python3 tools/core/sync.py --check` → tutti exit 0. Tra i test eseguiti ce ne sono che lanciano il
  gancio (senza config, con config, con config rotta) e che tirano `tools/hooks/` in un'istanza finta;
  prova di forza: in una copia temporanea del repo far uscire il gancio con codice 2 (o fargli ignorare
  `assistant.supervisor`) → almeno un test fallisce; togliere `tools/hooks/` dalle radici del core
  in `sync.py` → almeno un test fallisce.
- **Files:** `.github/workflows/audit.yml` `scripts/audit/` `tools/hooks/` `tools/core/sync.py`
- **Fails if:** un passo bloccante esce ≠ 0; non esistono test del gancio o della nuova radice; i test
  passano con un gancio che blocca o che ignora la config, o con `tools/hooks/` fuori dal core.

### C16 [core] — Il repo pubblico non contiene nomi d'istanza, strumenti privati o percorsi personali
- **Observe:** `bash scripts/audit/secret-scan.sh` → exit 0. Sui file toccati dalla fase (kernel IT/EN,
  `tools/hooks/`, `os/skills/ricerca-contesto/`, `config/company.example.yaml`, comando setup IT/EN,
  voce del changelog IT/EN):
  `grep -rnE '/Users/|/home/|C:\\\\Users|~/\.claude/skills|caveman' <file>` → nessun risultato;
  nessun nome di persona, di azienda reale, di repo d'istanza privata o di strumento privato
  (monitor delle sessioni, assistenti su altre macchine) compare come testo: le fonti di
  `context_sources` d'esempio sono segnaposto generici.
- **Files:** `os/kernel/` `tools/hooks/` `os/skills/ricerca-contesto/` `config/company.example.yaml` `os/agents/admin/commands/` `system/CHANGELOG.md` `system/CHANGELOG.en.md`
- **Fails if:** compare un percorso personale, il nome di un'istanza, di una persona o di uno
  strumento privato, o un nome di skill personale come dipendenza della voce compatta.
