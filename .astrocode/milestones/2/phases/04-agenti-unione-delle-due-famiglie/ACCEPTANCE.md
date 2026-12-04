# Accettazione — Fase 4: agenti, unione delle due famiglie

Checklist per Andrea, da confermare prima di chiudere la fase. Ogni voce dice lo stato di partenza
che deve esistere perché la si possa controllare.

- [ ] **Andrea può ritrovare nel repo l'unione che ha approvato.** Precondizione: master con la fase
  eseguita (MANIFEST `0.14.0`) e `PLAN.md` con le risposte registrate alle sezioni A, B e C. In
  `os/agents/` vede 15 cartelle (i 12 di prima più `hr`, `legal`, `judge`), nessuna sotto un nome
  dell'altra famiglia; per ogni agente fuso i comandi nuovi sono quelli della tabella, con il gemello
  `.en.md`, e nessun comando di prima è sparito.

- [ ] **Andrea può leggere l'indice degli agenti in italiano e in inglese, generato.** Precondizione:
  master a `0.14.0`. `os/agents/AGENTS.md` e `AGENTS.en.md` elencano i 15 agenti una volta sola, con
  missione, skill di base e comandi nella lingua del file; rilanciare
  `python3 tools/core/agents-index.py` non cambia nulla; la mappa degli handoff è in
  `os/protocols/agent-handoffs.md` e include `hr`, `legal`, `judge`.

- [ ] **Andrea può aprire tre agenti a campione e trovarli completi e puliti.** Precondizione: master a
  `0.14.0`. `judge` (due fonti per ogni numero, esiti, cosa non fa, rapporto con `controller`), `hr`
  (dati retributivi solo in `vault/`, confine con `ceo` e `admin onboard-person`) e `ceo` (comandi
  `priorities`, `pending`, `skip`, `reflect`, nessun "non esiste un agente HR"): riga di base sotto il
  titolo con `context-search` per prima, uguale in IT ed EN; nessun nome d'azienda, cliente, persona,
  istanza o percorso personale.

- [ ] **Andrea può vedere la CI fermare un agente senza skill di base.** Precondizione: un branch di
  prova dal master a `0.14.0`. Togliendo la riga di base da un `AGENT.md`, o mettendoci una skill che
  non esiste, la CI di `audit.yml` diventa rossa e nomina l'agente; rimettendo la riga torna verde.

- [ ] **Andrea può migrare un'istanza ferma alla 0.13.0 senza perdere nulla.** Precondizione:
  un'istanza di prova con il core `0.13.0`, un comando locale in `os/agents/cfo/commands/` e uno in
  `os/agents/chief-of-staff/commands/`, un agente locale `os/agents/moderator/`, e un `CLAUDE.md` che
  cita `os/agents/chief-of-staff/AGENT.md` e lo slug `[cfo]`. Il pull dal master (prima `--dry-run`,
  poi reale) porta i comandi locali sotto `finance` e `cos`, lascia `moderator` com'è, elenca i
  riferimenti nel `CLAUDE.md` senza modificarlo; `sync.py --check` è verde e un secondo pull non cambia
  nulla.

- [ ] **Andrea può fare un checkpoint e vedere un rollback proposto da admin.** Precondizione: un clone
  di prova del master a `0.14.0` con il repo pulito. `/admin checkpoint` propone il tag `v0.14.0` e
  chiede conferma prima del push; `/admin rollback list` elenca i tag e `/admin rollback <tag>` mostra
  quali file di sistema ripristinerebbe (mai `company/` né `vault/`) e chiede l'approvazione prima di
  scrivere.
