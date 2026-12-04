<!-- astro-discuss: captured -->
# Fase 1 — Distribuzione del core

## Obiettivo

company-os diventa il master unico del core comune: modulo RAG, agenti, skill, protocolli e
regole del kernel. Ogni istanza ne riceve una copia bloccata e verificata, aggiornata in
automatico, senza che nessuno debba ricordarsene.

## Stato di partenza (verificato il 2026-12-04)

- Il modulo RAG esiste solo nelle istanze private. Il suo master è un'istanza, quella il cui
  `config/rag-profile.json` ha `"master": true`. Le copie hanno `sync.py` identico ma non stanno
  tutte nello stesso posto (`scripts/rag/` oppure `tools/rag/`).
- Meccanismo RAG attuale: `MANIFEST` con sha256 e versione di ogni file del modulo;
  `sync.py --check` (exit 1 se la copia non combacia); `--update-manifest` (solo nel master);
  `--to ../repo` (solo dal master, push). `config/rag-profile.json` è del singolo repo e resta
  fuori dal modulo. Le varianti `.en.md` non sono nel MANIFEST.
- `osctl export-template` copia nella direzione opposta (istanza → template) le radici `os`,
  `tools`, `scripts`, `.github`, `bootstrap`, `zones`, `Home.md`, con la lista `template_owned`.

## Decisioni (prese da Andrea)

1. **Il master del RAG passa a company-os in questa fase (1A).** Il modulo RAG entra in
   company-os con `"master": true`; l'istanza che oggi è master diventa una copia come le
   altre. Un solo master per tutto il core.
2. **Le regole comuni del kernel stanno in un file a parte, bloccato e distribuito (2A)**
   (proposta di percorso: `os/kernel/core.md` + `core.en.md`). Il `CLAUDE.md` di ogni istanza lo
   richiama e tiene solo le parti proprie dell'istanza. Il `CLAUDE.md` del template fa lo stesso.
3. **I file del core sono bloccati nelle istanze (3A).** Una modifica a mano a un file del core
   fa fallire `--check`. Le varianti dell'istanza sono file locali accanto, in un percorso
   fuori dal MANIFEST (proposta: `os/local/`), che il sync non tocca mai.
4. **Aggiornamento automatico, tirato dalle istanze (4 A1).** Un workflow GitHub in ogni
   istanza, programmato ogni notte e avviabile a mano (`workflow_dispatch`): scarica il core da
   company-os (pubblico, senza token), lancia il sync e, se qualcosa cambia, apre una PR
   "core vX.Y.Z" con l'elenco dei file. La PR si unisce da sola quando la CI dell'istanza è
   verde. La CI dell'istanza lancia `--check` a ogni push. Il workflow fa parte del template,
   quindi ogni istanza lo riceve con il core. company-os non conosce le istanze.

## Scope

Dentro:
- import del modulo RAG in company-os come master (codice, test, README IT/EN, profilo del
  template con `"master": true`);
- generalizzazione di `MANIFEST`/`sync.py` dal solo RAG all'intero core: modulo RAG, `os/agents/`,
  `os/skills/`, `os/protocols/`, file del kernel comune; versione unica del core;
- `sync.py --from <percorso o URL di company-os>` (pull) accanto a `--check` e
  `--update-manifest`; `--to` resta solo come aiuto manuale o va tolto (vedi domande);
- workflow notturno con PR e auto-merge, e step `--check` nella CI d'istanza, entrambi nel template;
- file del kernel comune estratto da `CLAUDE.md` e richiamo dal `CLAUDE.md` del template;
- test del sync (selftest in `scripts/audit/tests/`), voce di changelog, documentazione IT/EN.

Fuori (fasi successive di questa milestone):
- il contenuto delle sei regole di portfolio (fase 2), delle skill unificate (fase 3) e
  dell'unione degli agenti (fase 4): questa fase costruisce il canale, non riempie il core;
- la migrazione delle singole istanze: si fa con la prima PR automatica in ciascuna, dopo
  questa fase.

## Vincoli

- Repo pubblico: niente nomi di istanze, clienti o percorsi personali nei file. Il profilo
  RAG del template non contiene pattern d'istanza.
- `config/rag-profile.json` e i file `os/local/` restano dell'istanza e il sync non li tocca.
- I guardrail CI di company-os restano verdi; i file nuovi seguono il bilinguismo IT/EN.
- L'auto-merge nelle istanze richiede che la CI dell'istanza abbia almeno `--check` e i suoi
  test: se manca la CI, la PR resta aperta invece di unirsi.

## Domande aperte (raccomandazione mia, da confermare con Andrea)

1. **Cartelle del core nelle istanze.** Oggi il RAG sta in `scripts/rag/` in alcune istanze e in
   `tools/rag/` in un'altra. Raccomando che il core abbia lo stesso percorso ovunque, quello di
   company-os: la prima PR automatica sposta i file. In alternativa, ogni istanza dichiara nel
   suo profilo dove tiene il core (più flessibile, ma il sync deve tradurre i percorsi).
2. **Rapporto con `osctl export-template`.** Con company-os master, il core non deve più
   risalire dalle istanze al template. Raccomando di aggiungere i percorsi del core a
   `template_owned`, così l'export non li sovrascrive, e di lasciare l'export solo per quello
   che non è core. In alternativa si ritira l'export.
3. **`sync.py --to`.** Raccomando di toglierlo: con il pull automatico spingere dal master
   non serve, e il master non deve conoscere le istanze.
4. **Granularità della versione.** Raccomando una sola versione del core (un solo MANIFEST con
   `# version`), legata alla versione di company-os. In alternativa, un MANIFEST per area
   (RAG, agenti, skill, protocolli, kernel) con versioni separate.
