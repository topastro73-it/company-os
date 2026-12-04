# Piano — Fase 1: distribuzione del core

Obiettivo: company-os diventa il master unico del core comune (modulo RAG, agenti, skill,
protocolli, regole del kernel). Un solo `tools/core/sync.py` con un solo `tools/core/MANIFEST`
(sha256 + `# version` = versione di `system/CHANGELOG.md`); le istanze tirano il core con
`--from`, lo verificano con `--check`, e un workflow notturno del template apre e unisce la PR.
Canone vincolante: CONTEXT.md (decisioni 1–8), CRITERIA.md (C1–C13), ADR-004…ADR-008.

## Ondate

| Ondata | Task (paralleli) | Perché in quest'ordine |
|---|---|---|
| W1 | t1, t2, t3, t4 | file disgiunti, nessuna dipendenza: RAG, sync, kernel, export-template |
| W2 | t5, t6 | workflow e documentazione usano le opzioni reali di `sync.py` (t2) e i percorsi del kernel (t3) |
| W3 | t7 | il MANIFEST si genera solo quando tutti i file del core hanno il contenuto finale |
| W4 | t8 | changelog 0.11.0 e MANIFEST rigenerato alla stessa versione |

## Scelte di progetto fissate dal piano (valgono per tutti i task)

- **Percorsi.** Sync generalizzato in `tools/core/sync.py`, manifest unico in `tools/core/MANIFEST`
  (senza estensione: `.gitignore` ignora `*.json`). Modulo RAG in `tools/rag/` (CONVENTIONS: CLI e
  librerie in `tools/`), wrapper dentro il modulo: `tools/rag/rag-{index,embed,search,refresh}.py`,
  che mettono `tools/` su `sys.path` e importano `rag.cli`. Kernel comune in
  `os/kernel/core.md` + `os/kernel/core.en.md`. Varianti d'istanza in `os/local/` (mai nel
  MANIFEST, mai toccate dal sync).
- **Un solo `sync.py` nel repo** (C1 lo cerca con `find -name sync.py`): il `rag/sync.py`
  dell'istanza sorgente NON si importa; il modulo RAG non ha più `VERSION` né `sync`.
- **Cos'è il core.** Il core è la lista esplicita del MANIFEST. `--update-manifest` (solo master)
  la ricostruisce dai file tracciati da git (`git ls-files`, così file ignorati e `__pycache__`
  restano fuori) sotto le radici fisse `CORE_ROOTS = ("tools/core/", "tools/rag/", "os/agents/",
  "os/skills/", "os/protocols/", "os/kernel/")`, meno `CORE_EXCLUDE` = gli indici che mescolano voci
  d'istanza (`os/agents/AGENTS.md`, `os/skills/SKILLS.md`, `os/protocols/README.md` e i loro `.en.md`)
  e `tools/core/MANIFEST` stesso. Le varianti `.en.md` / `.it.md` sono voci normali con il loro hash.
  `--check` e `--from` non scansionano directory: lavorano sulla lista; un file in una radice del
  core che non è nel MANIFEST (agente o skill propri dell'istanza) è un avviso, non un errore.
- **Formato MANIFEST.** Intestazione di commento senza nomi d'istanza (rimanda ad ADR-004/ADR-008),
  `# version X.Y.Z`, poi righe `<sha256>  <percorso relativo alla radice del repo>` ordinate.
  Voci rifiutate (exit 2, messaggio che nomina la voce): percorsi assoluti, con `..`, sotto
  `config/`, `os/local/`, `.github/workflows/`, e duplicati che differiscono solo per maiuscole.
- **Radice.** `--root <dir>`, default = radice git della cartella corrente, altrimenti la cartella
  corrente. Mai dedotta da `__file__` (il workflow esegue il `sync.py` scaricato con `--root .`).
- **Master.** Il master è il repo con `config/rag-profile.json → "master": true` (letto con `json`,
  senza importare il pacchetto `rag`). `--update-manifest` su un non-master → exit ≠ 0, MANIFEST
  intatto. `--from` su un repo master → exit ≠ 0 ("il master non tira il core").
- **Versione unica.** Su master, `--check` fallisce se `# version` ≠ versione della voce più recente
  di `system/CHANGELOG.md`; `--update-manifest` prende la versione da lì. Nelle istanze il changelog
  è loro: il confronto non si fa. `--from` rifiuta un downgrade (versione sorgente < locale) senza
  `--force`.
- **Pull (`--from <cartella | URL>`).** Cartella locale oppure URL `https://`, `http://` o `file://`
  di un archivio `.tar.gz` (es. codeload di GitHub per un ref esplicito), solo stdlib (`urllib`,
  `tarfile` con estrazione sicura: `filter="data"` dove disponibile, altrimenti controllo manuale
  dei membri — niente link, niente percorsi assoluti o con `..`), nessun token. Passi: legge il
  MANIFEST sorgente e lo valida; verifica ogni sha256 della sorgente contro il suo MANIFEST prima di
  scrivere (mismatch → exit ≠ 0, nulla scritto); scrive ogni file in un temporaneo accanto e lo
  installa con `os.replace`; ripristina il bit eseguibile per wrapper e `sync.py`; rimuove solo le
  voci presenti nel MANIFEST locale precedente e assenti dal nuovo, e solo se l'hash locale è ancora
  quello vecchio (altrimenti avviso e il file resta); scrive il MANIFEST per ultimo. Un file
  esistente non nel vecchio MANIFEST con hash diverso dal nuovo è un **conflitto**: si riporta
  nell'output (e nel report) e si sovrascrive, perché il percorso del core è unico (decisione 5).
  Non tocca mai `config/`, `os/local/`, `CLAUDE.md`, né file fuori dal MANIFEST. Output: versione
  ricevuta e liste aggiunti / aggiornati / rimossi / conflitti; "nessun cambiamento" quando è tutto
  uguale (e in quel caso non riscrive nulla, nemmeno il MANIFEST). `--dry-run` stampa le stesse liste
  senza scrivere. `--report <file>` scrive un corpo PR in markdown (titolo `core vX.Y.Z`, liste dei
  file); `--github-output <file>` appende `changed=true|false` e `version=X.Y.Z`.
- **`--check`.** Exit 1 con il nome di ogni file `mancante`, `modificato` (sha256 diverso) o voce non
  valida; avviso (exit 0) per file extra nelle radici del core e se `CLAUDE.md` non cita
  `os/kernel/core.md`. Le opzioni sono `--from`, `--check`, `--update-manifest` (+ `--root`,
  `--dry-run`, `--force`, `--report`, `--github-output`). `--to` non esiste: argparse lo rifiuta
  (exit 2) senza scrivere nulla.
- **CI e changelog intermedi.** Nessun guardrail bloccante di `audit.yml` controlla la presenza della
  voce di changelog (`scripts/audit/system-health.py` la segnala solo, ed è informativo; il
  pre-commit hook non la controlla): i commit intermedi restano verdi. La voce unica 0.11.0 arriva
  in t8, che è anche l'unico task che cambia versione.
- **Regole di commit per ogni task.** Ogni `.md` nuovo o modificato e il suo `.en.md` nello stesso
  commit (i18n-parity usa i timestamp git). Prima di committare ogni task esegue i passi bloccanti
  di `audit.yml`: `bash scripts/audit/secret-scan.sh`, `python3 scripts/audit/link-lint.py --strict`,
  `python3 scripts/audit/ledger-check.py`, `python3 -m unittest discover -s scripts/audit/tests`,
  `python3 scripts/audit/convention-check.py --strict`, `python3 scripts/audit/i18n-parity.py --strict`
  e, da t7 in poi, `python3 tools/core/sync.py --check`. Repo pubblico: nessun nome d'istanza, di
  cliente o di persona reale, nessun `/Users/` o `/home/` (unico nome GitHub ammesso: l'origine
  pubblica di company-os). Mai allentare i pattern di `secret-scan.sh`.

## Task

### t1 — Importare il modulo RAG in `tools/rag/` con company-os master
- **files:** tools/rag/__init__.py, tools/rag/chunker.py, tools/rag/cli.py, tools/rag/config.py, tools/rag/corpus.py, tools/rag/embedder.py, tools/rag/hybrid.py, tools/rag/keywords.py, tools/rag/privacy.py, tools/rag/profile.py, tools/rag/store.py, tools/rag/rag-index.py, tools/rag/rag-embed.py, tools/rag/rag-search.py, tools/rag/rag-refresh.py, tools/rag/README.md, tools/rag/README.it.md, tools/rag/tests/__init__.py, tools/rag/tests/test_rag.py, config/rag-profile.json, .gitignore, scripts/audit/i18n-parity-allow.txt, scripts/audit/tests/test_rag_module.py
- **depends_on:** —
- **criteri:** C1, C4, C11, C12
- **test:** test-after nello stesso task (codice importato da una fonte già testata; i test del
  modulo si adattano e si agganciano alla discovery).
- Fonte in sola lettura: il clone locale dell'istanza che oggi è master del RAG (`scripts/rag/` +
  `scripts/rag-*.py`, MANIFEST 1.0.0; il percorso lo dà chi esegue, mai scritto nel repo). Copiare i `.py` del modulo e i test; **non** copiare `sync.py`, `VERSION`,
  `MANIFEST`, `__pycache__`, il `config/rag-profile.json` né `scripts/audit/tests/test_rag.py`
  dell'istanza.
- Pulizia: ogni riferimento "ADR-015 (del repo master)" → ADR-004/ADR-008 di company-os; ogni
  `scripts/rag/` → `tools/rag/`; nessun nome d'istanza o percorso personale. `__init__.py` non
  legge più `VERSION`: `VERSION` si ricava da `# version` di `tools/core/MANIFEST` se esiste,
  altrimenti `"dev"`. `config.py`: `REPO_ROOT` resta `parent.parent.parent` (stessa profondità).
- Wrapper in `tools/rag/`: `sys.path.insert(0, <cartella tools/>)`, poi `from rag.cli import …`;
  docstring con `python3 tools/rag/rag-index.py …`; bit eseguibile (`chmod +x`) su tutti e quattro.
- `tests/test_rag.py`: `SCRIPTS` → `tools/`, `load_script` cerca i wrapper in `tools/rag/`; togliere
  l'import di `sync` e la classe che testa `rag.sync` (il sync si testa in t2). Fixture: solo nomi
  chiaramente fittizi (sostituire cognomi plausibili come in `cf-rossi` con nomi inventati); se
  `secret-scan.sh` segnala qualcosa, costruire il fixture a runtime, mai toccare i pattern.
- README: base inglese `tools/rag/README.md` + `tools/rag/README.it.md` (CONVENTIONS), tradotti dal
  README IT/EN della fonte, con percorsi `tools/rag/`, comandi dei wrapper, ruolo di
  `config/rag-profile.json` e nessuna menzione di `--to`.
- `config/rag-profile.json` (versionato: `.gitignore` riammette `config/**/*.json`):
  `{"repo": "company-os", "master": true, "restricted_prefixes": [], "restricted_patterns": [],
  "config_file": "config/company.yaml", "env_include_restricted": false}`.
- `.gitignore`: aggiungere `system/rag/` (indice del RAG); ancorare `local/` → `/local/` così
  `os/local/` (varianti d'istanza) resta versionabile.
- `scripts/audit/i18n-parity-allow.txt`: aggiungere `tools/rag/README.md` (README con base inglese,
  come `tools/osctl/README.md`).
- `scripts/audit/tests/test_rag_module.py`: protocollo `load_tests` che carica
  `tools/rag/tests/test_rag.py` (così `unittest discover -s scripts/audit/tests` li esegue) più due
  controlli di cablaggio del template: il profilo si carica con `master: true` e nessun pattern;
  `git check-ignore system/rag/x` dice ignorato e `git check-ignore os/local/x.md` dice non ignorato.

### t2 — `tools/core/sync.py` generalizzato: `--check`, `--update-manifest`, `--from`, niente `--to`
- **files:** tools/core/sync.py, scripts/audit/tests/test_core_sync.py, .gitattributes
- **depends_on:** —
- **criteri:** C1, C2, C3, C4, C5, C6, C7, C8, C11
- **test:** test-first nello stesso task: scrivere prima `test_core_sync.py` (fallisce perché lo script
  non c'è), poi `sync.py` fino al verde, un solo commit. I test lanciano lo script vero via
  `subprocess` (come `test_export_template.py`) e importano eventuali funzioni solo dentro il corpo
  dei test (`importlib` sul percorso), mai a livello di modulo.
- Comportamento: tutto quanto in "Scelte di progetto" (radici, esclusioni, formato, master, versione,
  pull, check, report). Docstring in testa con uso e opzioni in italiano (unica guida del codice; la
  guida per l'operatore sta in `os/protocols/sync.md`, t6). Bit eseguibile.
- `.gitattributes`: `text eol=lf` per `tools/core/**`, `tools/rag/**`, `os/**`, `CLAUDE.md`,
  `CLAUDE.en.md` (hash stabili tra sistemi).
- Test (tutti su master e istanza finti in `tempfile`, contenuti fittizi; il master finto ha
  `config/rag-profile.json` con `master: true`, `system/CHANGELOG.md` con una voce, `git init` e file
  tracciati in tutte le radici del core più un indice escluso):
  1. `--update-manifest` sul master: elenca i file delle radici, esclude gli indici e i file non
     tracciati, versione = changelog; ogni sha256 coincide con `hashlib` calcolato nel test; poi
     `--check` exit 0.
  2. Master: voce nuova in cima al changelog senza rigenerare → `--check` exit 1; `--update-manifest`
     la allinea → exit 0.
  3. Istanza vuota (solo `git init` + `CLAUDE.md` d'istanza): `--from <master>` → ogni file del
     MANIFEST identico byte per byte, MANIFEST identico, `--check` exit 0, versione nell'output,
     `CLAUDE.md` con lo stesso sha256 di prima.
  4. Secondo `--from` → nessun mtime cambiato sotto il core, output "nessun cambiamento",
     `--github-output` con `changed=false`, nessun report di file.
  5. Istanza vecchia (due file alterati e MANIFEST alterato) → `--from` li riporta in linea e li
     elenca; `--report` contiene `core vX.Y.Z` e i percorsi; `--github-output` con `changed=true`.
  6. `--check` exit 1 e nome del file per: riga aggiunta a un protocollo, a un file RAG, al kernel;
     file cancellato; file vecchio con MANIFEST nuovo. Un `--from` successivo riporta exit 0.
  7. Varianti locali e config: `os/local/` con un file che ha lo stesso nome relativo di un file del
     core, `config/rag-profile.json` con `master: false` e pattern propri, `config/company.yaml`:
     sha256 identici dopo pull e check, nessun file creato o cancellato lì; `--check` exit 0; una
     modifica in `os/local/` lascia `--check` a exit 0. Agente extra dell'istanza in `os/agents/` →
     avviso, exit 0.
  8. Prune: voce tolta dal MANIFEST del master → rimossa nell'istanza se intatta; se modificata
     localmente → resta, con avviso.
  9. `--dry-run` elenca aggiunti/aggiornati/rimossi/conflitti e non scrive nulla.
  10. Voci rifiutate nel MANIFEST sorgente (`/abs`, `../x`, `config/x`, `os/local/x`,
      `.github/workflows/x.yml`, duplicato per maiuscole) e sha256 della sorgente che non combacia
      → exit ≠ 0 e istanza intatta.
  11. `--update-manifest` in un'istanza (`master: false`) → exit ≠ 0, MANIFEST invariato; `--from` in
      un repo master → exit ≠ 0.
  12. Downgrade (sorgente con versione minore) → exit ≠ 0 senza `--force`, applicato con `--force`.
  13. `--to <cartella vuota>` → exit ≠ 0, cartella ancora vuota; `--help` non nomina `--to`.
  14. Pull da URL (C8): archivio `.tar.gz` del master finto (prefisso di cartella come codeload)
      servito da `http.server` su `127.0.0.1` (porta 0, thread) e anche via `file://` → stesso
      risultato del test 3; un archivio con membro `../evil` o link simbolico → exit ≠ 0, nulla
      scritto fuori dall'istanza.
  15. Bit eseguibile dei wrapper preservato dopo il pull.
  16. Sentinella dell'hash (C11): un file della sorgente alterato senza toccare il suo MANIFEST →
      `--from` rifiuta; questo test fallisce se la verifica sha256 viene tolta.

### t3 — Estrarre le regole comuni del kernel in `os/kernel/core.md` (IT/EN)
- **files:** os/kernel/core.md, os/kernel/core.en.md, CLAUDE.md, CLAUDE.en.md, scripts/audit/link-lint-allow.txt
- **depends_on:** —
- **criteri:** C5, C12
- **test:** nessun test di codice (contenuto); gate = link-lint `--strict` e i18n-parity `--strict`
  verdi; la presenza del file nel core e il comportamento al pull li coprono t2 e t7.
- `os/kernel/core.md` (frontmatter `status: attivo`, `area: kernel`) riceve, con testo invariato:
  "Prima riga di ogni risposta", "Come si invoca un agente", "Regole non negoziabili" 1–11 con la
  stessa numerazione (i rimandi tipo "regola 7" restano validi), "Commit format", "Frontmatter dei
  file .md". Aggiunge una sezione breve "Core e varianti locali": questo file è del core, bloccato,
  distribuito da company-os; non si modifica nell'istanza; le varianti vanno in `os/local/` e
  valgono in aggiunta, nell'ordine core → `os/local/` → `CLAUDE.md` d'istanza. Nessun percorso
  `tools/core/…` in backtick qui (link-lint gira prima che t2 sia integrato).
- `CLAUDE.md`: tiene intestazione con `{company}`, "Orientamento rapido", "Template", il blocco
  `<!-- astro-code -->` (gestito da `ac`, resta nel file d'istanza); al posto delle sezioni spostate
  mette l'import di Claude Code `@os/kernel/core.md` e una riga che cita `os/kernel/core.md` e
  `os/local/` con la precedenza. Le regole non negoziabili non compaiono più nel `CLAUDE.md`.
- `CLAUDE.en.md` e `os/kernel/core.en.md`: stessa operazione in inglese (`@os/kernel/core.en.md`).
- `scripts/audit/link-lint-allow.txt`: `os/local/` (cartella creata dall'istanza al primo uso, come
  `local/`).

### t4 — `osctl export-template` non esporta più il core
- **files:** tools/osctl/lib/export_template.py, config/export.example.yaml, os/agents/admin/commands/export-template.md, os/agents/admin/commands/export-template.en.md, scripts/audit/tests/test_export_template.py
- **depends_on:** —
- **criteri:** C9, C6
- **test:** test-first nello stesso task: prima i casi nuovi in `test_export_template.py`, poi il
  codice. Nuovi simboli importati solo dentro il corpo del test.
- Codice: `core_paths(repo)` legge `tools/core/MANIFEST` della sorgente (righe `digest  percorso`,
  parser locale minimo, nessun import di `tools/core`); `CORE_OWNED` costante con le radici interamente
  del core (`tools/core/**`, `tools/rag/**`, `os/kernel/**`). `plan_export` tratta come
  `template_owned` l'unione di config, `CORE_OWNED`, i percorsi del MANIFEST e le loro varianti
  `.en.md`; così un agente o una skill propri dell'istanza (fuori MANIFEST) si esportano ancora.
  Default di `exclude` anche in codice: `os/local/**`.
- `config/export.example.yaml`: in `template_owned` `tools/core/**`, `tools/rag/**`, `os/kernel/**`
  con commento "il resto del core (agenti, skill, protocolli del MANIFEST) è escluso in automatico
  leggendo `tools/core/MANIFEST`"; in `exclude` `os/local/**`.
- `export-template.md` + `.en.md`: il core non passa più dall'export (arriva alle istanze da
  company-os con il sync, ADR-008); `os/local/` non esce mai.
- Test: sorgente finta con `tools/core/MANIFEST` che elenca un protocollo, un file RAG e il kernel;
  modifiche nella sorgente a quei tre e a un file non core → il dry-run non elenca i tre file del
  core e elenca il non core; con `--apply` su un clone finto i file del core della destinazione hanno
  gli stessi byte di prima; un file in `os/local/` non compare; un agente extra fuori MANIFEST compare.

### t5 — Workflow `core-sync` del template e CI richiamabile
- **files:** .github/workflows/core-sync.yml, .github/workflows/audit.yml
- **depends_on:** t2
- **criteri:** C10, C6, C11, C12
- **test:** nessun unittest sul YAML (CONVENTIONS: niente test che leggono il sorgente); la logica
  decisionale (cambiato / non cambiato, titolo, elenco) vive in `sync.py` ed è testata in t2 (test
  4–5). Prova manuale nel task: eseguire in una cartella temporanea i comandi dei passi `run:`
  contro un master locale (sostituendo solo la sorgente) e verificare `changed=true` con elenco e
  `changed=false` senza PR.
- `.github/workflows/core-sync.yml` (fuori dal MANIFEST: `GITHUB_TOKEN` non può scrivere sotto
  `.github/workflows/`; arriva alle istanze col template/bootstrap):
  - `on: schedule` (cron giornaliero a minuto non tondo, es. `17 4 * * *`) e `workflow_dispatch`
    con input opzionale `ref` (default: ramo di default della sorgente);
    `concurrency: { group: core-sync, cancel-in-progress: false }`;
    `permissions: contents: write, pull-requests: write`.
  - Job `sync`: salta se `github.repository` è l'origine pubblica di company-os; se
    `config/rag-profile.json` dice `"master": true` in un altro repo fallisce con il messaggio
    "imposta master: false" (istanza appena creata dal template). Sorgente:
    `vars.CORE_SOURCE` o, se vuota, l'URL pubblico di company-os; `git clone --depth 1 [--branch
    <ref>]` in `$RUNNER_TEMP` senza token. Esegue il `sync.py` **scaricato**:
    `python3 "$SRC/tools/core/sync.py" --root . --from "$SRC" --report "$RUNNER_TEMP/core-pr.md"
    --github-output "$GITHUB_OUTPUT"`. Se `changed == 'true'`: branch fisso `core-sync`, commit
    `change: core vX.Y.Z`, `git push --force`, PR idempotente (`gh pr list --head core-sync` → `gh pr
    edit` oppure `gh pr create`) con titolo `core vX.Y.Z` e corpo dal report. Se `false`: nessun
    branch, nessuna PR.
  - Job `check` (`needs: sync`, solo se `changed == 'true'`): `uses: ./.github/workflows/audit.yml`
    con `ref: core-sync` — è la CI dell'istanza, che le PR aperte con `GITHUB_TOKEN` non farebbero
    partire da sole.
  - Job `merge` (`needs: [sync, check]`, solo se check verde): `gh pr merge core-sync --squash
    --delete-branch --auto`; se GitHub rifiuta l'auto-merge perché la PR è già unibile (repo senza
    branch protection), `gh pr merge --squash --delete-branch`. Se `audit.yml` dell'istanza non è
    richiamabile o fallisce, la PR resta aperta.
- `.github/workflows/audit.yml`: aggiungere `workflow_call` con input `ref` (stringa, opzionale);
  checkout con `ref: ${{ inputs.ref || github.ref }}`; lo step unittest diventa
  `python3 -m unittest discover -s scripts/audit/tests` (oggi passa: 110 test; con t1 include i test
  RAG). Lo step `--check` del core lo aggiunge t7 (prima non esiste il MANIFEST).

### t6 — Documentazione per chi gestisce un'istanza (protocollo sync e setup)
- **files:** os/protocols/sync.md, os/protocols/sync.en.md, os/agents/admin/commands/setup.md, os/agents/admin/commands/setup.en.md
- **depends_on:** t2, t3
- **criteri:** C13, C4, C12
- **test:** nessun test di codice; gate link-lint `--strict` (cita `tools/core/sync.py`,
  `tools/core/MANIFEST`, `os/kernel/core.md`, `config/rag-profile.json`, che devono esistere o essere
  in allowlist) e i18n-parity `--strict`.
- `os/protocols/sync.md` + `.en.md`: nuova sezione "Core: master company-os → istanze": cosa è core
  (MANIFEST, radici, indici esclusi), un solo master e una sola versione (ADR-004, ADR-008), come
  ricevere il core la prima volta e poi (`python3 <clone>/tools/core/sync.py --root . --from
  <cartella o URL .tar.gz>`, `--dry-run`, `--check`), dove vanno le varianti (`os/local/`) e cosa
  il sync non tocca (`config/`, `os/local/`, `CLAUDE.md`), cosa fa fallire `--check`, il workflow
  notturno e la sua PR "core vX.Y.Z" con merge dopo la CI, come si corregge il core (solo in
  company-os, poi `--update-manifest` e voce di changelog). Nessuna menzione di `--to` se non per dire
  che non esiste più.
- `setup.md` + `.en.md`: in "Fase 5 — Verifica" (o una fase finale dedicata, senza rinumerare le
  altre) i due passi una tantum per un'istanza nuova: `config/rag-profile.json → "master": false` e
  `"repo"` con il nome dell'istanza; in GitHub attivare "Allow GitHub Actions to create and approve
  pull requests"; primo `--from` manuale o `workflow_dispatch`.

### t7 — Generare il MANIFEST del core e accendere `--check` in CI
- **files:** tools/core/MANIFEST, .github/workflows/audit.yml, scripts/audit/tests/test_core_sync.py
- **depends_on:** t1, t2, t3, t4, t5, t6
- **criteri:** C1, C3, C7, C9, C10, C11, C12
- **test:** test-after (il MANIFEST reale esiste solo dopo questo task); i controlli sul repo vero si
  aggiungono a `test_core_sync.py` nello stesso commit.
- `python3 tools/core/sync.py --update-manifest` sul repo (versione 0.10.0 = changelog attuale);
  `--check` exit 0. Verificare a mano che il MANIFEST copra `tools/rag/` (codice e README),
  `os/agents/`, `os/skills/`, `os/protocols/`, `os/kernel/core.md` + `core.en.md`, `tools/core/sync.py`.
- `audit.yml`: step bloccante "Core check" `python3 tools/core/sync.py --check` (con `if:
  hashFiles('tools/core/sync.py') != ''`, così un'istanza senza core non si rompe). Il workflow
  richiamato da `core-sync` lo esegue quindi anche sul branch della PR.
- Nuova classe in `test_core_sync.py` sul repo vero: `--check` exit 0; versione del MANIFEST ==
  voce più recente di `system/CHANGELOG.md` e `system/CHANGELOG.en.md`; ogni voce tracciata da git e
  non ignorata; nessuna voce sotto `config/`, `os/local/`, `.github/`; nessun `/Users/`, `/home/` o
  `C:\Users` nel MANIFEST; ogni voce è `template_owned` per `plan_export` (parità sync ↔ export, C9);
  le aree C1 presenti (almeno una voce per `tools/rag/`, `os/agents/`, `os/skills/`, `os/protocols/`
  e `os/kernel/core.md`).
- Da qui ogni modifica futura a un file del core richiede `--update-manifest` nello stesso commit.

### t8 — Changelog 0.11.0, nota di migrazione e MANIFEST alla nuova versione
- **files:** system/CHANGELOG.md, system/CHANGELOG.en.md, tools/core/MANIFEST
- **depends_on:** t7
- **criteri:** C7, C13, C12, C11
- **test:** gate = test di t7 (versione MANIFEST == changelog) e `--check` verdi dopo il bump.
- Voce `## [0.11.0] — feat: distribuzione del core da company-os` in cima a entrambi i changelog,
  righe `feat(core)`, `feat(rag)`, `change(kernel)`, `change(admin)`, `feat(ci)`: master unico in
  company-os (RAG compreso), MANIFEST unico versionato, `--from` (cartella o URL), `--check`,
  `--update-manifest` solo master, `--to` tolto, kernel in `os/kernel/core.md`, varianti in
  `os/local/`, export-template senza core, workflow notturno con PR e merge dopo la CI, `--check` in
  CI. Nota di migrazione per le istanze: spostare le varianti in `os/local/`; vecchi percorsi del
  RAG (`scripts/rag/`, `scripts/rag-*.py`, `tools/rag/rag-*.py` di layout diversi, `MANIFEST` e
  `VERSION` del modulo) da rimuovere a mano dopo la prima PR; chi era master del RAG mette
  `"master": false`; `.gitignore`: `local/` → `/local/` e `system/rag/`; copiare
  `.github/workflows/core-sync.yml` e lo step `--check` di `audit.yml` (non arrivano col sync);
  attivare l'impostazione Actions per le PR.
- Poi `python3 tools/core/sync.py --update-manifest` (porta `# version` a 0.11.0) e `--check` exit 0.
  Commit: `feat: core distribution from company-os (0.11.0)`.

## Rinviato (non sono task)

- Indici `os/agents/AGENTS.md`, `os/skills/SKILLS.md`, `os/protocols/README.md` nel core (oggi
  mescolano voci d'istanza).
- `zones/*/CLAUDE.md` e `os/workflows/` nel core.
- Tag di release automatici e pull da tag invece che dal ramo di default.
- Sottocomando `osctl core` che avvolge `sync.py`.
- Aggiornare i rimandi "kernel rule §N (`CLAUDE.md`)" nei file di agenti e protocolli (restano
  validi grazie all'import).
- Riempire il core (regole di portfolio, skill unificate, agenti uniti): fasi 2–4.

## Domande per Andrea

> Risposte: tutte confermate come raccomandato (Andrea, 2026-12-04, "tutte come consigli").

1. **Workflow fuori dal MANIFEST.** `.github/workflows/core-sync.yml` (e lo step `--check` di
   `audit.yml`) non sono core: il `GITHUB_TOKEN` non può modificare file sotto `.github/workflows/`,
   quindi una PR del sync che li toccasse fallirebbe. Arrivano col template (istanze nuove) o si
   copiano una volta (istanze esistenti, nota di migrazione). Il sync rifiuta voci in
   `.github/workflows/`. Raccomandazione: accettare; l'alternativa è un PAT con scope `workflow` in
   ogni istanza, contro la regola "senza segreti".
2. **Merge via CI richiamata nello stesso workflow, non solo auto-merge GitHub.** Le PR aperte con
   `GITHUB_TOKEN` non fanno partire la CI dell'istanza, quindi l'auto-merge "a CI verde" da solo non
   scatterebbe mai (o scatterebbe senza CI sui repo privati senza branch protection). Il workflow
   richiama `audit.yml` dell'istanza sul branch `core-sync` e solo se è verde abilita l'auto-merge
   (o unisce direttamente se il repo non ha protezioni). Se `audit.yml` dell'istanza non è
   richiamabile, la PR resta aperta. Raccomandazione: accettare.
3. **Indici fuori dal core in questa fase.** `AGENTS.md`, `SKILLS.md`, `os/protocols/README.md` (IT/EN)
   restano dell'istanza perché elencano anche agenti e skill propri. Raccomandazione: accettare e
   rivederlo in fase 4.
4. **`.en.md` dentro il MANIFEST.** Oggi il MANIFEST del RAG le esclude; nel core sono voci normali,
   così un'istanza in inglese riceve le traduzioni e `--check` le protegge. Raccomandazione: accettare.
5. **RAG in `tools/rag/` con i wrapper dentro il modulo.** Il master attuale usa `scripts/rag/` +
   `scripts/rag-*.py`; CONVENTIONS mette CLI e librerie in `tools/`. Il percorso è unico per tutte
   le istanze (decisione 5), quindi un'istanza su due cambia comunque percorso. Raccomandazione:
   `tools/rag/`.
6. **`os/local/` e il `.gitignore`.** Il `.gitignore` attuale ha `local/` non ancorato: ignorerebbe
   anche `os/local/` e le varianti non finirebbero mai in git. Il piano lo ancora a `/local/` nel
   template, e la nota di migrazione lo chiede alle istanze. Inoltre il profilo RAG tratta ogni
   cartella `local/` come 🔴 (pattern fisso `(^|/)(vault|local)(/|$)`), quindi le varianti in
   `os/local/` non entrano nella ricerca RAG. Raccomandazione: tenere `os/local/` con queste due
   conseguenze accettate; in alternativa rinominare in `os/instance/` ed evitare entrambe (il piano
   cambia solo nei nomi).
7. **Pull dal ramo di default, non dall'ultimo tag.** L'ultimo tag pubblicato è `v0.8.0` mentre il
   changelog è a 0.10.0: i tag non sono mantenuti. Il workflow tira il ramo di default (ogni commit
   lì ha `--check` verde, versione coerente) con `ref` sovrascrivibile a mano; il sync rifiuta i
   downgrade. Raccomandazione: accettare; passare ai tag quando ci sarà un rilascio con tag.
8. **Blocco astro-code resta in `CLAUDE.md`.** Il blocco `<!-- astro-code -->` lo gestisce `ac` nel
   `CLAUDE.md`: spostarlo nel kernel lo farebbe reinserire e lo distribuirebbe a istanze che non usano
   astro-code. Raccomandazione: lasciarlo nel `CLAUDE.md` del template.
9. **Il master non tira, l'istanza nuova deve dichiararsi non-master.** Chi crea un'istanza dal
   template eredita `config/rag-profile.json` con `"master": true`; `--from` e il workflow falliscono
   con un messaggio chiaro finché non si mette `false` (passo in `/admin setup`). Raccomandazione:
   accettare (meglio un errore visibile che un'istanza convinta di essere master).
10. **Nessun README in `tools/core/`.** La guida del sync per chi gestisce un'istanza sta in
    `os/protocols/sync.md` (IT/EN, che è core e quindi arriva a tutte le istanze); `sync.py` ha la
    sua docstring. Raccomandazione: accettare (un posto solo da tenere allineato).
