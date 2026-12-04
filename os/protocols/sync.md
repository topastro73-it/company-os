# Sync — ciclo di vita dei file tra git e Drive

Due piani, due master: il **sistema** vive in git, l'**operativo** vive su Drive.
`osctl` (in `tools/osctl/`) muove i file nella direzione dichiarata da `sync:` in `config/acl.yaml`.

## 1. Un solo master per file

Ogni file ha **un solo master**. Mai two-way sullo stesso file.

| Direzione | Zone | Master | L'altro lato è |
|---|---|---|---|
| `git_to_drive` (publish) | `_os`, `shared` | git | copia read-only su Drive |
| `drive_master` (snapshot) | direzione, commerciale, clienti, prodotto, finance, compliance, marketing | Drive | snapshot versionato in `company/` (finance → `vault/`) |

In sessione admin puoi editare lo snapshot `company/` **solo** se il file è git-master
o se subito dopo ripubblichi la modifica sul master Drive; altrimenti edita su Drive.

## 2. Publish (git → Drive)

`osctl publish` distribuisce il sistema sulle zone Drive:
- `zones/` → i `CLAUDE.md` di zona e il contesto (`_OS/`, root, `90-Condivisi/`)
- `os/` selezionati (agenti, protocolli, workflow, template, skill) → `_OS/`
- `tools/viewer/viewer.html` → `_OS/`
- seed iniziali di `company/` al bootstrap

**Quando**: obbligatorio dopo ogni merge di una modifica di sistema (vedi
`os/protocols/changelog.md`); il collaboratore lavora sempre sull'ultima versione pubblicata.
Su Drive questi file sono **read-only**: nessuno li modifica lì — le modifiche passano da git.

## 3. Snapshot (Drive → git)

`osctl snapshot` scarica le zone Drive-master e committa:
- zone standard → `company/{zona}/` (es. `10-Commerciale/` → `company/commerciale/`)
- `40-Finance/` → `vault/finance/` (repo privato dell'admin, mai nel repo principale)
- commit: `[snapshot] drive: YYYY-MM-DD`

**Quando**:
- **Nightly** — GitHub Action con service account (backup e versioning completo anche dell'operativo)
- **Al `/close` admin** — così la sessione chiude con lo stato reale delle zone

Git resta il versioning e il backup di tutto, ma per le zone Drive-master è **copia**, non master.

## 4. Conflitti — il master vince

Se lo stesso file risulta modificato su entrambi i lati:
1. **Vince il master** della zona (Drive per le zone operative, git per `_os`/`shared`)
2. La versione perdente non si butta: salvala come `{nome}.conflict-YYYY-MM-DD.md`
   accanto allo snapshot e segnala all'admin nel summary del sync
3. Mai merge automatico tra i due lati: chi ha scritto sul lato sbagliato ri-applica a mano sul master

Prevenzione: non editare mai lo snapshot di una zona Drive-master se non sei in grado di
riportare subito la modifica su Drive.

## 5. Conversione Google Doc

I deliverable per umani vengono pubblicati **anche** come Google Doc nella stessa cartella,
così chiunque con accesso Drive li apre e commenta senza installare nulla. La conversione
scatta in publish quando:
- il frontmatter ha `render: gdoc`, **oppure**
- il frontmatter `type:` è tra i default di `config/acl.yaml` →
  `publish.gdoc_default_for: [report, proposta, qbr, investor-update]`

Regole:
- il `.md` resta il **source of truth**; il Google Doc è un artefatto rigenerabile
- edit sostanziali ricevuti come commenti sul Doc → si riportano nel `.md`, poi si ri-renderizza
- il Doc rigenerato **sovrascrive** il precedente (stesso file, stesso ID: i link non si rompono)

## 6. Se osctl non è disponibile

MCP/rete/credenziali assenti non bloccano il lavoro:
1. **Lavora sui file** che hai (snapshot `company/` per l'admin, cartella Drive locale per i collaboratori)
2. Segnala: "osctl non disponibile — modifiche locali pronte, sync al ripristino"
3. Le modifiche di sistema restano in git e si pubblicano al primo `osctl publish` utile
4. Al ripristino: prima `snapshot` (allinei lo stato), poi `publish` (distribuisci il sistema)
5. Nessuna operazione manuale su Drive che simuli il sync (rischio doppio master)

## 7. Core: master company-os → istanze

Oltre ai due piani git/Drive, il **core** (agenti, skill, protocolli, kernel, modulo RAG) ha un solo master:
**company-os**. Le istanze non ricevono push: lo **tirano** (ADR-004, ADR-008).

**Cos'è il core.** La lista esplicita di file in tools/core/MANIFEST: una riga `sha256  percorso` per file
e la riga `# version X.Y.Z`. Il MANIFEST lo genera il master dai file tracciati sotto `tools/core/`,
`tools/rag/`, `os/agents/`, `os/skills/`, `os/protocols/` e `os/kernel/` (regole comuni del kernel in
`os/kernel/core.md`). Restano fuori gli indici che mescolano voci d'istanza (`os/agents/AGENTS.md`,
`os/skills/SKILLS.md`, `os/protocols/README.md` e i gemelli `.en.md`): sono dell'istanza.

**Una sola versione.** Il core ha un'unica versione, quella di `system/CHANGELOG.md` di company-os.
Le istanze non hanno una versione propria del core: il loro changelog è loro.

**Riceverlo la prima volta e poi.** Dalla radice dell'istanza, con un clone di company-os accanto
oppure con un archivio `.tar.gz`:

```bash
python3 <clone>/tools/core/sync.py --root . --from <clone>              # cartella locale
python3 <clone>/tools/core/sync.py --root . --from <URL .tar.gz>        # es. archivio di un ref di GitHub
python3 <clone>/tools/core/sync.py --root . --from <clone> --dry-run    # elenca, non scrive
python3 tools/core/sync.py --check                                      # verifica
```

Il pull verifica ogni sha256 della sorgente prima di scrivere, installa i file in modo atomico e scrive
il MANIFEST per ultimo. Un secondo pull senza novità non cambia nulla. Una versione più vecchia della
tua viene rifiutata (serve `--force`). Un file tolto dal core viene rimosso se è intatto; se l'hai
modificato in locale resta e compare un avviso. `--report FILE` scrive il testo della PR e
`--github-output FILE` appende `changed=` e `version=`. Non serve alcun token.
Il sync in direzione opposta (dal master verso una cartella) non esiste più.

**Dove vanno le varianti.** In `os/local/` (agenti, skill o protocolli propri dell'istanza). Il sync
non lo legge e non lo scrive mai. Un file proprio in una cartella del core (per esempio un agente
extra in `os/agents/`) non viene toccato: `--check` lo segnala come avviso, senza fallire.

**Cosa il sync non tocca mai.** `config/` (compreso `config/rag-profile.json` con i pattern
dell'istanza), `os/local/`, `CLAUDE.md`, i workflow in `.github/workflows/` e ogni file fuori dal
MANIFEST. Una voce del MANIFEST sorgente che punti lì viene rifiutata.

**Cosa fa fallire `--check`** (exit 1, con il nome del file): un file del core modificato, cancellato
o con un hash diverso dal MANIFEST; un MANIFEST che non c'è o ha voci non valide; sul master, un
`# version` diverso dalla voce più recente di `system/CHANGELOG.md`. Exit 2: sorgente o MANIFEST
sorgente non validi nel pull. Il rimedio in un'istanza è sempre rifare `--from`: non si corregge il
core a mano.

**Workflow notturno.** `.github/workflows/core-sync.yml` (non fa parte del core: arriva col template o
si copia una volta) gira ogni notte e a mano (`workflow_dispatch`, con un ref opzionale). Scarica la
sorgente senza token (la variabile `CORE_SOURCE` dell'istanza la sposta, vuota = company-os
pubblico), tira il core e, se è cambiato, apre o aggiorna la PR **core vX.Y.Z** dal branch
`core-sync`. Poi richiama `audit.yml` dell'istanza su quel branch e solo se è verde unisce la PR
(auto-merge, altrimenti merge diretto). Se la CI non passa, la PR resta aperta per essere guardata.
Il workflow si ferma se `config/rag-profile.json` dice `"master": true` in un'istanza.

**Come si corregge il core.** Solo in company-os, mai in un'istanza: modifica il file, aggiungi la
voce di `system/CHANGELOG.md`, lancia `python3 tools/core/sync.py --update-manifest` (solo il master
lo permette) e committa tutto insieme. Le istanze lo ricevono alla notte successiva.

**Skill rinominate.** Il core porta `tools/core/RENAMES`, la mappa `<vecchio> <nuovo>` dei nomi di
cartella delle skill (ADR-013). La mappa è cumulativa, senza catene né ripetizioni; una mappa non valida
nella sorgente ferma il pull con exit 2 prima di scrivere. Per ogni vecchia cartella `os/skills/<vecchio>/`
ancora presente nell'istanza il pull:
- tratta i file del vecchio MANIFEST come sempre (rimossi se intatti, avviso se modificati: restano);
- **sposta** in `os/skills/<nuovo>/`, con lo stesso sottopercorso e byte per byte, ogni file non del
  core (una nota o un file aggiunto a mano); se la destinazione esiste o è un file del core, avvisa di
  una collisione e il file resta dov'è: non sovrascrive e non cancella mai;
- avvisa se esiste `os/local/skills/<nuovo>/` (la skill locale ombreggia quella del core).

Poi **segnala**, senza modificare nulla, i riferimenti ai vecchi nomi in `os/local/`, `zones/`,
`config/` (esclusi i `*.example.yaml`), `CLAUDE.md`, `CLAUDE.en.md`, `os/skills/SKILLS*.md` e
`os/agents/AGENTS*.md`: una riga `file:riga: vecchio → nuovo` per ognuno, nell'output e nel `--report`,
da sistemare a mano. `--dry-run` mostra spostamenti e segnalazioni senza scrivere. Il secondo pull non ha
più nulla da spostare. Per usare la mappa un pull a mano va fatto con il `sync.py` nuovo.

**Agenti rinominati.** Lo stesso meccanismo vale per gli agenti: il core porta `tools/core/RENAMES-AGENTS`,
la mappa `<vecchio> <nuovo>` dei nomi di cartella in `os/agents/` (ADR-014), con le stesse regole
(cumulativa, senza catene né ripetizioni, exit 2 prima di scrivere se non è valida o se non è nel
MANIFEST della sorgente). Per ogni vecchia cartella `os/agents/<vecchio>/` ancora presente il pull:
- **sposta** in `os/agents/<nuovo>/`, con lo stesso sottopercorso e byte per byte, ogni file non del
  core; la cartella nuova può esistere già (due vecchi agenti possono confluire in uno);
- in caso di **collisione** (la destinazione esiste o è un file del core) avvisa e il file resta dov'è:
  non sovrascrive e non cancella mai;
- avvisa se esiste `os/local/agents/<nuovo>/`.

Segnala, senza modificare nulla, i riferimenti ai vecchi nomi negli stessi file della scansione delle
skill: `agents/<vecchio>`, lo slug `[<vecchio>]`, il comando `/<vecchio>` e, per i nomi con trattino, il
nome intero. L'output e il `--report` hanno la sezione "Agenti rinominati" (spostamenti e collisioni)
e i riferimenti nella sezione già esistente. `--dry-run` non scrive; il secondo pull non sposta nulla.
