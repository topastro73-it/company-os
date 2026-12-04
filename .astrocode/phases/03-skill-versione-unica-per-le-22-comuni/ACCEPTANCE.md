# Accettazione — Fase 3: una versione unica di ogni skill

Checklist per Andrea, da confermare prima di chiudere la fase. Ogni voce dice lo stato di partenza
che deve esistere perché la si possa controllare.

- [ ] **Andrea può ritrovare nel repo le scelte che ha approvato.** Precondizione: master con la
  fase eseguita (MANIFEST `0.13.0`) e `PLAN.md` con le risposte registrate alle tabelle A e B.
  Aprendo `os/skills/` vede 32 cartelle, una per skill, con i nomi inglesi della tabella B, nessuna
  `personal-todo` né `system-admin`; `tools/core/RENAMES` ha una riga per ogni nome cambiato.

- [ ] **Andrea può leggere l'indice delle skill raggruppato per ambito, in italiano e in inglese.**
  Precondizione: master a `0.13.0`. `os/skills/SKILLS.md` e `SKILLS.en.md` elencano le 32 skill una
  volta sola, sotto gli 8 ambiti, con la description nella lingua del file; rilanciare
  `python3 tools/core/skills-index.py` non cambia nulla.

- [ ] **Andrea può aprire tre skill a campione e trovarle complete e pulite.** Precondizione: master a
  `0.13.0`. Una fusa (es. `customer-success`), una in ingresso (`publish-to-drive`) e una rinominata
  (es. `invoicing-sync`): frontmatter con `name` uguale alla cartella, description intera in italiano
  e in inglese, `ambito` della lista; `SKILL.en.md` presente; nessun nome d'azienda, cliente, istanza
  o percorso personale; `publish-to-drive` segue il modello Drive master + PREPARE → APPROVE → EXECUTE.

- [ ] **Andrea può migrare un'istanza ferma alla 0.12.0 senza perdere nulla.** Precondizione:
  un'istanza di prova con il core `0.12.0` (skill sotto i vecchi nomi), un file locale dentro
  `os/skills/admin-controllo/`, una skill locale in `os/local/skills/` e un `CLAUDE.md` che cita
  `os/skills/ricerca-contesto/SKILL.md`. Il pull dal master (prima `--dry-run`, poi reale) sposta le
  cartelle nei nomi nuovi, porta il file locale nella cartella nuova, elenca il riferimento nel
  `CLAUDE.md` senza modificarlo; `sync.py --check` è verde e un secondo pull non cambia nulla.

- [ ] **Andrea può usare le skill da Claude Code nell'istanza migrata.** Precondizione: la stessa
  istanza dopo il pull, con `python3 tools/hooks/link-hook.py` e `python3 tools/hooks/link-skills.py`
  lanciati (o una sessione aperta con il gancio SessionStart). Aprendo una sessione nuova di Claude
  Code nell'istanza, l'elenco delle skill mostra le 32 del core e quella locale, senza errori sul
  campo `ambito`; `.claude/skills/` non compare in `git status`.

- [ ] **Andrea può vedere il gancio nominare la skill di base nuova.** Precondizione: istanza con il
  gancio `UserPromptSubmit` collegato. A ogni messaggio il promemoria dice di caricare
  `context-search`, e il kernel IT/EN nomina la stessa skill.
