# Piano — Fase 2: sei regole di portfolio nel kernel

Obiettivo: il kernel distribuito (`os/kernel/core.md` + `core.en.md`) porta le sei regole di
comportamento (supervisore a ogni messaggio senza eccezioni con la skill `ricerca-contesto`,
dichiarazione di ruolo opzionale `: mondo-ruolo <slug>`, voce compatta come opzione, ricerca nel
contesto prima di rispondere, astro-code quando è installato, riga di trasparenza con `Skills`);
le parti variabili stanno in `config/company.yaml → assistant:`. Un gancio del core
(`tools/hooks/supervisor.sh`) lo ricorda a ogni messaggio senza mai bloccare; `/admin setup` lo
collega in `.claude/settings.json` dell'istanza. Canone vincolante: CONTEXT.md (decisioni 1–9),
CRITERIA.md (C1–C16), ADR-009, ADR-010; formato e meccanismo del core da ADR-004…ADR-008.

## Ondate

| Ondata | Task (paralleli) | Perché in quest'ordine |
|---|---|---|
| W1 | t1, t2, t3, t4, t5 | file disgiunti, nessuno tocca il MANIFEST: gancio, helper di collegamento, skill, config d'esempio, export-template |
| W2 | t6 | il kernel cita il gancio (t1) e la skill (t3) con percorsi che link-lint verifica e le chiavi della config (t4); primo task che rigenera il MANIFEST |
| W3 | t7 | `tools/hooks/` diventa radice del core: servono i file (t1, t2, t3), `CORE_OWNED` aggiornato (t5) e il MANIFEST di t6 |
| W4 | t8 | `/admin setup` richiama l'helper (t2); rigenera il MANIFEST dopo t7 |
| W5 | t9 | changelog 0.12.0 e MANIFEST alla nuova versione, per ultimo; gate finale |

La catena t6 → t7 → t8 → t9 è obbligata: ognuno di questi task cambia un file elencato nel
MANIFEST e quindi deve rigenerare `tools/core/MANIFEST` nello stesso commit; un file, un
proprietario per ondata.

## Scelte di progetto fissate dal piano (valgono per tutti i task)

- **MANIFEST verde a ogni commit.** Sul master `sync.py --check` (passo bloccante di `audit.yml`)
  fallisce se un file elencato nel MANIFEST ha sha256 diverso o se `# version` ≠ voce più recente
  di `system/CHANGELOG.md`. Un file nuovo sotto una radice del core non ancora nel MANIFEST è solo
  un avviso (exit 0). Quindi: i task di W1 aggiungono file nuovi (skill, file sotto `tools/hooks/`,
  che non è ancora radice) o file fuori dal core, e non toccano il MANIFEST; ogni task che cambia un
  file già elencato (t6 kernel, t7 `tools/core/sync.py`, t8 setup) chiude con
  `python3 tools/core/sync.py --update-manifest` alla versione corrente **0.11.0** (il changelog non
  cambia fino a t9); t9 aggiunge la voce 0.12.0 e rigenera il MANIFEST come ultimo passo. Ogni
  rigenerazione include anche i file nuovi già committati nelle radici (es. la skill di t3 entra nel
  MANIFEST con t6).
- **Changelog una volta sola**, in t9 (stessa scelta della fase 1: nessun guardrail bloccante
  controlla la voce per commit; la voce 0.12.0 descrive tutta la fase). È anche l'unico task che
  cambia versione.
- **Gancio.** `tools/hooks/supervisor.sh`, bash, committato `100755`, LF
  (`.gitattributes: tools/hooks/** text eol=lf`). Legge e ignora lo stdin JSON; nessuna rete,
  nessuna chiamata a `rag-search`; `trap 'exit 0' EXIT` e `exit 0` finale: esce sempre 0, mai una
  decisione di blocco in stdout, nulla su stderr. Config: `R="${CLAUDE_PROJECT_DIR:-$(pwd)}"`,
  `F="$R/config/company.yaml"`, lettura con `python3 -I -c '…' "$F" 2>/dev/null || true` (prova
  `import yaml`, altrimenti regex di riga sulla sezione `assistant:` per `supervisor:`, e sul top
  level per `language:`); default `ceo` se manca python3, manca la config, la config è vuota,
  rotta, binaria o illeggibile; slug accettato solo se `^[a-z0-9-]+$`. Non importa
  `tools/osctl/lib/config.py` (il gancio deve funzionare anche dove osctl non c'è). Stampa un
  promemoria generico: supervisore `<slug>` prende il messaggio; carica la skill
  `ricerca-contesto` prima di rispondere; subagenti solo se servono due o più competenze; riga
  finale con `Agents` mai `none` e `Skills` compilato. Testo in italiano, in inglese se
  `language: en` (C3 d). Nessun nome d'istanza.
- **Collegamento del gancio.** Helper stdlib `tools/hooks/link-hook.py` (core, distribuito):
  `python3 tools/hooks/link-hook.py [--root <dir>]` crea o fonde `.claude/settings.json` con
  `{"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":"\"$CLAUDE_PROJECT_DIR\"/tools/hooks/supervisor.sh"}]}]}}`:
  idempotente (riconosce il gancio già presente dal comando, non lo duplica), conserva ogni altra
  chiave e ogni altro gancio, scrive atomico con indentazione 2, exit ≠ 0 senza scrivere se il file
  esistente non è JSON valido (messaggio in italiano). `.claude/` non è una radice del core: il file
  resta dell'istanza, fuori dal MANIFEST, mai toccato dal pull.
- **Exec bit.** `tools/hooks/supervisor.sh` entra in `EXEC_FILES` di `sync.py` (il pull ripristina
  il bit). L'helper si invoca con `python3`, niente bit.
- **Skill `ricerca-contesto`.** `os/skills/ricerca-contesto/SKILL.md` + `SKILL.en.md`, frontmatter
  `name: ricerca-contesto` (uguale in EN), `description`, `ambito`, `status: attivo`, `area` (regola
  del frontmatter del kernel). È il primo file skill con `name`/`description`: modello per la fase 3.
  Comando di ricerca, esattamente quello di `tools/rag/README.md`:
  `python3 tools/rag/rag-search.py "<domanda>"` (con `--semantic` solo se esiste un indice
  semantico; il wrapper aggiorna l'indice incrementale). 🔴 escluso secondo `llm.restricted`.
  Passi nell'ordine: (1) ricerca nel RAG del repo; (2) fonti di `assistant.context_sources` in sola
  lettura, passo saltato se la chiave manca o è vuota; (3) citazione dei file trovati; (4)
  dichiarazione nella riga finale (`RAG: yes` solo se la ricerca è stata fatta davvero; "non
  trovato" invece di inventare). Voce nell'indice `os/skills/SKILLS.md` + `.en.md` (fuori dal core,
  `CORE_EXCLUDE`).
- **Kernel.** Le regole 1–11 restano con la numerazione attuale. Nuova sezione
  `## Comportamento dell'assistente` (EN `## Assistant behaviour`) dopo "Regole non negoziabili" e
  prima di "Commit format", con sottosezioni nello stesso ordine in IT e EN: supervisore a ogni
  messaggio (con la negazione esplicita: l'eccezione "le domande pure hanno risposta diretta" non
  esiste più); almeno una skill attiva, `ricerca-contesto` di base; ricerca nel contesto prima di
  rispondere; voce (`normal` | `compact`, compatta descritta per intero: risposta prima, frasi
  brevi, fatti tecnici intatti, solo chat, prosa piena per avvisi di sicurezza, azioni
  irreversibili, bozze e domande); modelli per compito (`assistant.models.lookup|routine|critical`
  per i subagenti; la sessione principale la sceglie la persona, l'agente propone il cambio senza
  farlo; nessun router esterno); dichiarazione di ruolo (`: mondo-ruolo <slug>` come primo comando
  solo con `assistant.role_marker: true`, monitor delle sessioni descritto in modo generico);
  astro-code quando è installato (il blocco di `ac init` resta in `CLAUDE.md`); riga di
  trasparenza `Model · Agents · Skills · Context · RAG · Style` + `assistant.transparency.extra_fields`,
  distinta dalla prima riga, con un esempio conforme. Chiavi di config scritte identiche nei due
  file; nessun valore d'azienda fisso. `CLAUDE.md` importa già il kernel: non si tocca.
- **Regole di commit per ogni task.** Ogni `.md` nuovo o modificato e il suo `.en.md` nello stesso
  commit. Prima di committare ogni task esegue i passi bloccanti di `audit.yml`:
  `bash scripts/audit/secret-scan.sh`, `python3 scripts/audit/link-lint.py --strict`,
  `python3 scripts/audit/ledger-check.py`, `python3 -m unittest discover -s scripts/audit/tests`,
  `python3 scripts/audit/convention-check.py --strict`, `python3 scripts/audit/i18n-parity.py --strict`,
  `python3 tools/core/sync.py --check`. Repo pubblico (C16): nessun nome d'istanza, di persona, di
  strumento privato, nessun `/Users/`, `/home/`, `~/.claude`, nessuna parola che nomini la skill
  personale di voce compatta. Nessun `AGENT.md` toccato (C13). Commit in inglese
  `<categoria>: <sintesi>`; solo t9 porta `(0.12.0)`.

## Task

### t1 — Gancio supervisore con i suoi test
- **id:** t1
- **files:** `tools/hooks/supervisor.sh` `.gitattributes` `scripts/audit/tests/test_supervisor_hook.py`
- **depends_on:** —
- **criteri:** C3, C4, C7, C9, C10, C12, C15, C16
- **test-first.** Scrivere prima `test_supervisor_hook.py` (unittest, `subprocess`,
  `skipUnless(shutil.which("bash"))`), che lancia lo script con `CLAUDE_PROJECT_DIR` su una
  cartella temporanea e lo stdin dell'evento `{"hook_event_name":"UserPromptSubmit","prompt":"ok"}`:
  senza config → exit 0, stdout nomina `ceo`, `ricerca-contesto`, `Skills`; config senza sezione
  `assistant:` → idem; `assistant: {supervisor: coo}` (e forma a blocco) → `coo` e non `ceo`;
  `language: en` → exit 0 e promemoria in inglese; config vuota, YAML rotto, binaria, illeggibile
  (`chmod 000`, saltato se root), slug non valido (`"Ceo; rm"`) → default `ceo`, exit 0; stdin vuoto
  e stdin non JSON → exit 0; `PATH` ridotto a una cartella con i soli comandi di base senza
  `python3` → exit 0 con default; in ogni caso stderr vuoto, nessun `"block"` né
  `"continue": false` in stdout, durata < 2 s; con `sandbox-exec` (macOS) o `unshare -rn` (Linux)
  disponibili, i casi senza config, `coo` e rotta danno lo stesso stdout senza rete (skip
  altrimenti); il file nel repo è eseguibile. Poi scrivere il gancio secondo le scelte fissate,
  aggiungere `tools/hooks/** text eol=lf` a `.gitattributes`, committare con
  `git update-index --chmod=+x`. `tools/hooks/` non è ancora radice: MANIFEST invariato.

### t2 — Helper che collega il gancio in .claude/settings.json
- **id:** t2
- **files:** `tools/hooks/link-hook.py` `scripts/audit/tests/test_link_hook.py`
- **depends_on:** —
- **criteri:** C5, C15
- **test-first.** Test in cartelle temporanee: senza `.claude/` → crea il file, JSON valido, un solo
  gancio con il comando atteso; secondo lancio → file identico (sha256 uguale); file con una chiave
  propria e un altro gancio `UserPromptSubmit` → chiave e gancio conservati, il nostro aggiunto una
  volta, e ancora una volta sola dopo un secondo lancio; file non JSON → exit ≠ 0 e file intatto; il
  comando registrato non contiene percorsi assoluti. Poi l'helper (stdlib, `--root` con default la
  cartella corrente, messaggi in italiano, nessuna dipendenza da `tools/osctl/`).

### t3 — Skill ricerca-contesto IT/EN
- **id:** t3
- **files:** `os/skills/ricerca-contesto/SKILL.md` `os/skills/ricerca-contesto/SKILL.en.md` `os/skills/SKILLS.md` `os/skills/SKILLS.en.md` `scripts/audit/tests/test_ricerca_contesto.py`
- **depends_on:** —
- **criteri:** C6, C9, C16
- **test-first.** Test sul repo vero: frontmatter dei due file analizzato con
  `tools/osctl/lib/config.py → load_yaml` o un parser minimale sul blocco `---`, `name` =
  `ricerca-contesto` in entrambi, `description` e `ambito` non vuoti; il comando di ricerca estratto
  dal primo blocco di codice della skill che contiene `rag-search.py`, con `<domanda>` sostituito da
  `agenti`, lanciato dalla radice → exit 0 e almeno un percorso di file del repo nell'output. Se la
  ricerca scrive l'indice, verificare che finisca in `system/rag/` (gitignorato); altrimenti lanciare
  su una copia temporanea. Poi i due file della skill (scelte fissate) e la voce nei due indici.
  Nuovi file sotto `os/skills/`: avviso di `--check`, MANIFEST invariato.

### t4 — Sezione assistant nella config d'esempio
- **id:** t4
- **files:** `config/company.example.yaml` `scripts/audit/tests/test_assistant_config.py`
- **depends_on:** —
- **criteri:** C8, C9, C10, C12, C16
- **test-first.** Test: `load_yaml("config/company.example.yaml")["assistant"]` ha `supervisor: ceo`,
  `voice: normal`, `role_marker: false`, `models` con `lookup`, `routine`, `critical`,
  `context_sources` vuoto, `transparency.extra_fields` vuoto; ogni chiave della sezione ha un
  commento sulla stessa riga o sopra (lettura del testo della sezione). Poi la sezione dopo `llm:`,
  nello stile esistente (commento di testata che rimanda al kernel, commenti in linea; valori dei
  modelli come segnaposto generici, nessuna fonte esterna reale, esempi di `context_sources` solo in
  commento come segnaposto).

### t5 — export-template tratta tools/hooks/ come core
- **id:** t5
- **files:** `tools/osctl/lib/export_template.py` `scripts/audit/tests/test_export_template.py`
- **depends_on:** —
- **criteri:** C14, C15
- **test-first.** Nel test di export, un file finto sotto `tools/hooks/` nella sorgente non è tra i
  file da copiare nel template (dry-run). Poi `"tools/hooks/**"` in `CORE_OWNED`.

### t6 — Le sei regole nel kernel IT/EN
- **id:** t6
- **files:** `os/kernel/core.md` `os/kernel/core.en.md` `scripts/audit/tests/test_kernel_rules.py` `tools/core/MANIFEST`
- **depends_on:** t1, t3, t4
- **criteri:** C1, C7, C8, C9, C10, C11, C12, C16
- **test-first.** Test strutturale sul repo vero: IT ed EN hanno lo stesso numero di sezioni `##`/`###`
  e di regole numerate; la sezione nuova esiste in entrambi; la riga di trasparenza d'esempio ha i
  campi `Model · Agents · Skills · Context · RAG · Style` nello stesso ordine in IT ed EN e non
  contiene `Agents: none`; le chiavi `assistant.*` citate sono le stesse nei due file e tutte
  presenti nella sezione di `config/company.example.yaml` (t4); nessuna intestazione del blocco di `ac init` ("The loop",
  "Rules that matter", "Invoking the commands") in `os/kernel/`. Poi la sezione come da scelte
  fissate. Verificare con `grep -rniE 'domand[ae] pur[ae]|pure question' os/ CLAUDE.md CLAUDE.en.md`
  che l'unica occorrenza sia la negazione nel kernel. Chiudere con
  `python3 tools/core/sync.py --update-manifest` (versione 0.11.0; entra anche la skill di t3) e
  `--check` verde.

### t7 — tools/hooks/ diventa radice del core
- **id:** t7
- **files:** `tools/core/sync.py` `scripts/audit/tests/test_core_sync.py` `tools/core/MANIFEST`
- **depends_on:** t1, t2, t3, t5, t6
- **criteri:** C2, C5, C14, C15
- **test-first.** In `test_core_sync.py`: la fixture del master aggiunge
  `tools/hooks/supervisor.sh` (eseguibile) e `os/skills/ricerca-contesto/SKILL.md`; `EXEC` include il
  gancio; nuovo test: pull in un'istanza vuota → gancio presente, identico, eseguibile, `--check`
  exit 0; modifica locale al gancio → `--check` exit 1 e l'output nomina il file; un
  `.claude/settings.json` dell'istanza resta con lo stesso sha256 dopo il pull; `test_core_areas_present`
  richiede `tools/hooks/` e `os/skills/ricerca-contesto/`. Poi `"tools/hooks/"` in `CORE_ROOTS` e
  `tools/hooks/supervisor.sh` in `EXEC_FILES` (docstring aggiornata). Chiudere con
  `--update-manifest` a 0.11.0 (entrano gancio e helper), `--check` verde e
  `test_every_entry_is_template_owned_for_export` verde grazie a t5.

### t8 — /admin setup collega il gancio
- **id:** t8
- **files:** `os/agents/admin/commands/setup.md` `os/agents/admin/commands/setup.en.md` `scripts/audit/link-lint-allow.txt` `tools/core/MANIFEST`
- **depends_on:** t2, t7
- **criteri:** C5, C13, C16
- **test-after** (il comportamento è coperto dai test di t2 e t7; qui solo documentazione). Nuovo
  passo prima di "Fase 5 — Verifica" (EN equivalente): `python3 tools/hooks/link-hook.py`, che
  registra il gancio come `UserPromptSubmit` in `.claude/settings.json` conservando chiavi e ganci
  esistenti e senza duplicarlo; nota che il file resta dell'istanza e fuori dal MANIFEST; Windows
  senza bash: avviso e passo saltato. In Fase 5 il controllo
  `echo '{}' | bash tools/hooks/supervisor.sh` → promemoria ed exit 0. In Fase 6 una riga nel recap.
  Se link-lint segnala `.claude/settings.json` (non esiste nel template), aggiungere `.claude/` alla
  allowlist con commento. Nessun `AGENT.md` toccato. Chiudere con `--update-manifest` a 0.11.0 e
  `--check` verde.

### t9 — Changelog 0.12.0 e MANIFEST alla nuova versione (gate finale)
- **id:** t9
- **files:** `system/CHANGELOG.md` `system/CHANGELOG.en.md` `tools/core/MANIFEST`
- **depends_on:** t1, t2, t3, t4, t5, t6, t7, t8
- **criteri:** C14, C15, C16 (gate di tutti)
- **test-after.** Voce in cima `## [0.12.0] — feat: …` IT ed EN con righe `feat(kernel)`,
  `feat(hooks)`, `feat(skills)`, `feat(config)`, `feat(admin)`, `feat(core)`, più la nota di
  migrazione per le istanze: aggiornare prima `tools/core/sync.py` (un `sync.py` vecchio rifiuta le
  voci sotto `tools/hooks/`; il workflow notturno usa già quello scaricato), poi pull, poi
  `python3 tools/hooks/link-hook.py`, poi la sezione `assistant:` in `config/company.yaml`
  (es. `voice: compact` per chi la vuole); togliere dal `CLAUDE.md` d'istanza le regole ora nel
  kernel e l'eccezione delle domande pure. Ultimo passo: `python3 tools/core/sync.py --update-manifest`
  (versione 0.12.0). Gate: tutti i passi bloccanti di `audit.yml`; prova di forza di C15 in una copia
  temporanea (gancio che esce 2 o ignora `assistant.supervisor`, `tools/hooks/` tolto da
  `CORE_ROOTS`) → almeno un test fallisce; `grep -rnE '/Users/|/home/|~/\.claude|caveman'` sui file
  della fase → nulla; `osctl export-template` in dry-run non elenca `tools/hooks/`. Commit
  `feat: portfolio rules in the kernel (0.12.0)`.

## Rimandato (non sono task)

- Il gancio che ricorda `: mondo-ruolo` quando `role_marker: true` e che elenca i campi di
  `extra_fields`: C10 lo rende facoltativo; il kernel copre la regola.
- Riga "Skill di base" negli `AGENT.md` (fase 4); unificazione delle skill (fase 3); migrazione
  delle istanze.

## Domande per Andrea

> Risposte: tutte confermate come raccomandato (Andrea, 2026-12-04, "tutte come consigli").

1. **Collegamento via script, non a mano.** Il passo di `/admin setup` richiama un piccolo helper del
   core, `tools/hooks/link-hook.py`, invece di far scrivere il JSON all'agente. Rende testabile
   "due lanci, un solo gancio, il resto conservato" (C5) e serve uguale alle istanze nella
   migrazione. Consiglio: sì.
2. **Promemoria del gancio bilingue.** Il gancio legge anche `language` e stampa il promemoria in
   inglese quando è `en`. Costo minimo, coerente con la regola 11. Consiglio: sì.
3. **Changelog in un solo commit finale** (t9), come in fase 1, invece di una voce per ogni commit
   intermedio: una sola voce 0.12.0 e un solo cambio di versione. Consiglio: sì.
