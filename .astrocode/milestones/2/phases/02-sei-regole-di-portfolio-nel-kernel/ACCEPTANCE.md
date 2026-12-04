# Accettazione — Fase 2: sei regole di portfolio nel kernel

Checklist da confermare a mano prima di chiudere la fase. Ogni voce dice lo stato da cui parte.

- [ ] **Andrea può leggere le sei regole nel kernel, in italiano e in inglese.**
  Precondizione: company-os su `master` dopo t9 (MANIFEST `# version 0.12.0`). Aprendo
  `os/kernel/core.md` e `core.en.md` trova la sezione "Comportamento dell'assistente" /
  "Assistant behaviour" con: supervisore a ogni messaggio e la frase che toglie l'eccezione delle
  domande pure, `ricerca-contesto` come skill di base, ricerca nel contesto prima di rispondere,
  voce `normal` | `compact` descritta per intero, modelli per compito, `: mondo-ruolo <slug>` solo
  con `role_marker: true`, astro-code quando è installato, riga
  `Model · Agents · Skills · Context · RAG · Style`. Nessun valore d'azienda scritto fisso.

- [ ] **Andrea può portare tutto in un'istanza nuova con un pull e vedere `--check` verde.**
  Precondizione: una cartella vuota con `git init` e un `CLAUDE.md` qualsiasi, senza
  `config/company.yaml`. Dopo `python3 <company-os>/tools/core/sync.py --root <istanza> --from <company-os>`
  ci sono il kernel nuovo, `tools/hooks/supervisor.sh` eseguibile, `tools/hooks/link-hook.py` e la
  skill `os/skills/ricerca-contesto/`; `sync.py --root <istanza> --check` esce 0.

- [ ] **Andrea può vedere il promemoria del supervisore a ogni messaggio, senza blocchi.**
  Precondizione: l'istanza del punto precedente, prima senza `config/company.yaml`, poi con
  `assistant:` → `supervisor: coo`, poi con una config rotta. In tutti e tre i casi
  `echo '{}' | bash tools/hooks/supervisor.sh` esce 0 e stampa il promemoria (supervisore `ceo`,
  `coo`, `ceo`), con `ricerca-contesto` e la riga finale con `Skills`.

- [ ] **Andrea può collegare il gancio con `/admin setup` senza perdere le sue impostazioni.**
  Precondizione: l'istanza con un `.claude/settings.json` che ha già una chiave propria e un altro
  gancio `UserPromptSubmit`. Seguendo il passo del setup (`python3 tools/hooks/link-hook.py`) due
  volte, il file è JSON valido, il gancio del core c'è una volta sola e il resto è intatto; aprendo
  una sessione Claude Code nell'istanza il promemoria arriva al primo messaggio, anche "ciao".

- [ ] **Andrea può far cercare il contesto con la skill `ricerca-contesto` sul template.**
  Precondizione: company-os con l'indice keyword locale (si crea da solo al primo lancio). Il
  comando scritto nella skill, con la domanda `agenti`, esce 0 e restituisce file del repo.

- [ ] **Andrea può accendere le opzioni dalla config senza toccare il core.**
  Precondizione: `config/company.example.yaml` dopo t4, con la sezione `assistant:` (default `ceo`,
  `normal`, `false`, nessuna fonte esterna). Ogni chiave ha un commento che dice cosa cambia; il
  changelog 0.12.0 IT/EN spiega la migrazione delle istanze (prima `tools/core/sync.py`, poi pull,
  collegamento del gancio, sezione `assistant:`).
