# Criteri di successo — Fase 4: agenti, unione delle due famiglie

Criteri pre-registrati prima di qualsiasi piano, derivati dall'obiettivo della fase, da
`CONTEXT.md` (decisioni 1–10, vincolanti) e dal canone (`PROJECT.md`, `CONVENTIONS.md`, ADR-011,
ADR-012, ADR-013, ADR-014, ADR-015).

Ri-registrazione del 2026-12-04: aggiunto C17 per la decisione 10 (judge su richiesta a ogni numero,
ADR-015). C1–C16 restano invariati: la decisione 10 non li contraddice.

Convenzioni usate sotto (tutti i comandi partono dalla radice del repo, percorsi relativi):
- `MASTER` è la radice di company-os. `BASE` è lo stato prima della fase: il commit `3b60f00`
  (`git rev-parse main` al momento della stesura = merge della fase 3 e registrazione dell'ADR-014),
  con `git show 3b60f00:tools/core/MANIFEST` che dice `# version 0.13.0`. `OLD` è una copia di `BASE`
  estratta in una cartella temporanea (`git archive 3b60f00 | tar -x -C "$OLD"`).
- `INST` è un'istanza finta in una cartella temporanea (`mktemp -d`, `git init`, un `CLAUDE.md`
  d'istanza qualsiasi). "Pull" significa `python3 "$MASTER/tools/core/sync.py" --root "$INST" --from <sorgente>`.
- `AMAP` è la mappa dei rinomini degli agenti (decisione 6): il file del core, sullo stile di
  `tools/core/RENAMES` (può essere una sezione di quel file o un file a sé), che il pull legge per
  spostare le cartelle degli agenti. Se non è individuabile in modo univoco, i criteri che la usano
  falliscono.
- "I 15 agenti" sono: `admin`, `ceo`, `compliance`, `controller`, `coo`, `cos`, `cto`, `delivery`,
  `finance`, `marketing`, `product`, `sales` (i 12 di company-os) più `hr`, `legal`, `judge`.
- "Nomi dell'altra famiglia" sono `chief-of-staff`, `cfo`, `product-manager`, `ceo-routine`,
  `onboarding`, `moderator`, `system-admin`.
- "Riga di base" è, sotto il titolo H1 di ogni `AGENT.md`, `**Skill di base:** context-search, …` e in
  ogni `AGENT.en.md` `**Base skills:** context-search, …` (decisione 5).
- "Copia temporanea del repo" è `git clone -q "$MASTER" "$TMP"` (gli script di audit leggono la radice
  git); le modifiche si fanno lì, mai su `MASTER`.

### C1 [core] — Il template ha esattamente i 15 agenti, nessuno sotto un nome dell'altra famiglia, ognuno completo in IT e in EN
- **Observe:** `ls -d os/agents/*/` → esattamente le 15 cartelle de "I 15 agenti", nessuna in più o in
  meno; nessuna cartella `os/agents/<nome>/` né `os/skills/<nome>/` per i nomi dell'altra famiglia
  (`chief-of-staff`, `cfo`, `product-manager`, `ceo-routine`, `onboarding`, `moderator`,
  `system-admin`). Ognuna delle 15 ha `AGENT.md` e `AGENT.en.md`; per ogni `.md` sotto
  `os/agents/<a>/` (comandi compresi) che non finisce in `.en.md` esiste il gemello `.en.md`.
  `python3 scripts/audit/i18n-parity.py --strict` → exit 0, e
  `git diff 3b60f00 -- scripts/audit/i18n-parity-allow.txt scripts/audit/link-lint-allow.txt` non
  aggiunge esenzioni per percorsi sotto `os/agents/`.
- **Cheap:** `test "$(ls -d os/agents/*/ | wc -l | tr -d ' ')" = 15`
- **Files:** `os/agents/` `scripts/audit/i18n-parity.py` `scripts/audit/i18n-parity-allow.txt` `scripts/audit/link-lint-allow.txt`
- **Fails if:** manca `hr`, `legal` o `judge`; entra `moderator`; un agente dell'altra famiglia entra
  accanto al suo omologo (es. `cfo` accanto a `finance`, `ceo-routine` accanto a `ceo`); `onboarding`
  o `system-admin` diventano un agente o una skill; un agente nuovo o un comando nuovo è solo in
  italiano o passa la parità grazie a un'esenzione aggiunta.

### C2 [core] — I nomi sono brevi, in inglese, e il controllo degli slug di commit li riconosce
- **Observe:** ogni cartella di `os/agents/` rispetta `^[a-z]+(-[a-z]+)*$`, è in inglese e breve (i 15
  nomi elencati sopra, nessun nome lungo descrittivo come `chief-of-staff` o `product-manager`).
  `python3 scripts/audit/convention-check.py --strict` → exit 0 su `MASTER`. In una copia temporanea
  del repo, aggiungere un file `.md` non tracciato con le righe `` `[hr] x: y` ``, `` `[legal] x: y` ``,
  `` `[judge] x: y` `` → il controllo resta exit 0; aggiungerne uno con `` `[cfo] x: y` `` (poi
  `` `[chief-of-staff] x: y` ``, `` `[moderator] x: y` ``) → exit ≠ 0 e l'output nomina lo slug.
- **Files:** `os/agents/` `scripts/audit/convention-check.py`
- **Fails if:** uno dei nuovi agenti non è nel roster (commit `[judge]` rifiutato); un vecchio slug
  dell'altra famiglia è ancora accettato; un nome è italiano o lungo.

### C3 [core] — Ogni AGENT.md e AGENT.en.md porta la riga di base sotto il titolo, con context-search per prima e solo skill che esistono
- **Observe:** per ognuno dei 15 agenti, in `AGENT.md` la prima riga non vuota dopo il titolo H1 è
  `**Skill di base:** context-search[, <skill>…]` e in `AGENT.en.md` è
  `**Base skills:** context-search[, <skill>…]`; `context-search` è il primo elemento; ogni nome
  elencato è una cartella `os/skills/<nome>/` con `SKILL.md` (nomi della fase 3: nessuna chiave di
  `tools/core/RENAMES`, es. `ricerca-contesto`, `admin-controllo`); l'elenco IT e quello EN dello stesso
  agente sono identici; nessun nome compare due volte nella stessa riga. Leggendo le righe: ogni
  agente con un dominio coperto da una skill del core la elenca (es. `finance` almeno una skill
  dell'ambito `finanza`, `sales` almeno una dell'ambito `vendite`), non solo `context-search`.
- **Files:** `os/agents/` `os/skills/` `tools/core/RENAMES`
- **Fails if:** un agente non ha la riga, o la ha in un punto diverso da sotto il titolo; manca in EN;
  `context-search` manca o non è prima; una skill citata non esiste o usa un vecchio nome; IT ed EN
  divergono.

### C4 [core] — La CI blocca una riga di base mancante, senza context-search o con una skill inesistente
- **Observe:** sul repo intatto ogni passo bloccante di `.github/workflows/audit.yml` esce 0. In una copia
  temporanea del repo, uno per volta (ripristinando tra un caso e l'altro): (a) togliere la riga di base
  da `os/agents/sales/AGENT.md`; (b) togliere `context-search` dalla riga di `os/agents/judge/AGENT.md`;
  (c) aggiungere `nonexistent-skill` alla riga di `os/agents/hr/AGENT.en.md`; (d) sostituire
  `context-search` con il vecchio nome `ricerca-contesto` in un `AGENT.md`; (e) creare
  `os/agents/demo/AGENT.md` e `AGENT.en.md` con un titolo e nessuna riga di base → in ogni caso almeno un
  passo bloccante di `.github/workflows/audit.yml` (non `|| true`) esce ≠ 0 e l'output nomina l'agente o
  il file. Il passo che lo fa ha un selftest in `scripts/audit/tests/` (CONVENTIONS: ogni guardrail ha
  il suo selftest).
- **Files:** `.github/workflows/audit.yml` `scripts/audit/` `os/agents/`
- **Fails if:** la CI passa su uno dei cinque casi; il controllo è solo informativo; guarda solo
  `AGENT.md` e non `AGENT.en.md`; accetta un vecchio nome di skill perché ancora mappato.

### C5 [core] — La mappa dei rinomini degli agenti è nel core, coerente e distribuita
- **Observe:** leggere `AMAP`: contiene esattamente le coppie `chief-of-staff → cos`, `cfo → finance`,
  `product-manager → product`, `ceo-routine → ceo` (eventuali altre coppie solo se il valore è uno dei
  15 agenti e la chiave non è una cartella esistente); ogni valore è una cartella di `os/agents/`;
  nessuna chiave è una cartella di `os/agents/`; nessuna chiave compare due volte; nessun valore è anche
  una chiave (niente catene o cicli); `moderator` non è una chiave (resta all'istanza). Il file di `AMAP`
  è nel `tools/core/MANIFEST` con sha256 uguale a `shasum -a 256`, quindi arriva alle istanze con il
  pull. La mappa delle skill di fase 3 (`tools/core/RENAMES`) mantiene tutte le sue righe.
- **Files:** `tools/core/` `tools/core/MANIFEST` `os/agents/`
- **Fails if:** manca una delle quattro coppie; un valore non esiste; la mappa non è nel MANIFEST;
  `moderator` viene mappato su un agente del core; una riga della mappa skill sparisce.

### C6 [core] — Il pull migra un'istanza con agenti sotto i nomi dell'altra famiglia: sposta, segnala i riferimenti senza toccarli, è idempotente e il dry-run non scrive
- **Observe:** creare `INST` e fare il pull da `OLD` → exit 0. Aggiungere in `INST` e committare cartelle
  locali sotto i vecchi nomi: `os/agents/chief-of-staff/AGENT.md` e
  `os/agents/chief-of-staff/commands/local-cmd.md`; `os/agents/cfo/commands/local-cash.md`;
  `os/agents/product-manager/commands/local-spec.md`; `os/agents/ceo-routine/commands/local-coach.md`;
  `os/agents/moderator/AGENT.md`; più file locali che li citano (il `CLAUDE.md` d'istanza e
  `os/local/regole.md` con `os/agents/chief-of-staff/AGENT.md`, `` `[cfo]` ``, `ceo-routine`,
  `product-manager`); annotare gli sha256 di tutti questi file.
  (1) Pull da `MASTER` con `--dry-run` → exit 0, elenca gli spostamenti previsti, e l'albero di `INST`
  è identico a prima (`git status --porcelain` vuoto, sha256 invariati).
  (2) Pull da `MASTER` (con `--report <file>`) → exit 0; `local-cmd.md`, `local-cash.md`,
  `local-spec.md`, `local-coach.md` si trovano sotto `os/agents/cos|finance|product|ceo/commands/` con lo
  stesso sha256 e non più sotto il vecchio nome; `os/agents/chief-of-staff/AGENT.md`, che collide con
  `os/agents/cos/AGENT.md` del core, non sovrascrive il file del core e non sparisce in silenzio (resta
  ed è segnalato come collisione, o è spostato in modo esplicito e segnalato); ogni file del core di
  `MASTER` è in `INST` identico (`cmp`); `os/agents/moderator/AGENT.md` è intatto e al suo posto;
  l'output o il report elenca i file locali che citano un vecchio nome di agente, con file e vecchio
  nome, e quei file hanno lo stesso sha256 di prima. Nessuna cartella con un nome chiave di `AMAP`
  resta in `INST/os/agents/`, salvo quelle che contengono solo file segnalati come collisione.
  `python3 "$MASTER/tools/core/sync.py" --root "$INST" --check` → exit 0.
  (3) Committare e rifare il pull da `MASTER` → exit 0, nessun file aggiunto, aggiornato, spostato o
  rimosso, `git status --porcelain` vuoto.
- **Files:** `tools/core/sync.py` `tools/core/` `tools/core/MANIFEST` `os/protocols/sync.md` `.github/workflows/core-sync.yml`
- **Fails if:** il pull ignora la mappa degli agenti (le vecchie cartelle restano accanto alle nuove con
  i comandi locali orfani); sovrascrive un file del core con uno locale o cancella un file locale;
  modifica un file locale per correggere un riferimento; non segnala i riferimenti (anche lo slug
  `[cfo]`); tocca `moderator`; il secondo pull cambia qualcosa; `--dry-run` scrive; `--check` fallisce.

### C7 [core] — L'indice AGENTS.md/AGENTS.en.md è generato dagli AGENT.md, la CI blocca un indice vecchio, resta fuori dal MANIFEST e include gli agenti locali
- **Observe:** lanciare il generatore (lo script indicato in `os/agents/AGENTS.md` o nella CI) su
  `MASTER` → `git diff --exit-code os/agents/AGENTS.md os/agents/AGENTS.en.md` → exit 0. L'indice IT
  elenca ognuno dei 15 agenti una sola volta con dati presi da `AGENT.md`, quello EN da `AGENT.en.md`
  (in EN nessuna missione in italiano); nessun nome dell'altra famiglia compare come agente. In una
  copia temporanea del repo, cambiare la descrizione o la riga di base di un `AGENT.md`, o aggiungere un
  agente valido, senza rigenerare → un passo bloccante di `.github/workflows/audit.yml` esce ≠ 0;
  rigenerare → exit 0. `grep -c 'os/agents/AGENTS' tools/core/MANIFEST` → 0. In `INST` dopo C6 il
  generatore produce un indice che elenca anche l'agente locale `moderator`, e un pull successivo non
  sovrascrive l'indice dell'istanza.
- **Files:** `os/agents/AGENTS.md` `os/agents/AGENTS.en.md` `tools/` `scripts/audit/` `.github/workflows/audit.yml` `tools/core/sync.py` `tools/core/MANIFEST`
- **Fails if:** l'indice è scritto a mano o differisce dal generato; manca un agente o ne elenca uno
  vecchio; la CI non si accorge di un indice vecchio; l'indice entra nel MANIFEST; nelle istanze gli
  agenti locali non compaiono.

### C8 [core] — Nessun riferimento a un nome dell'altra famiglia resta nel repo, fuori dalla mappa e dalla storia
- **Observe:** sui file tracciati esclusi il file di `AMAP`, `system/CHANGELOG.md`, `system/CHANGELOG.en.md`,
  `system/wiki/` e `.astrocode/` (test e fixture compresi solo se prendono i nomi dalla mappa):
  `git grep -nwE 'chief-of-staff|product-manager|ceo-routine|system-admin'` → nessun risultato;
  `git grep -nE 'agents/(cfo|moderator|onboarding)([/\`'"'"'") ]|$)|\`\[(cfo|moderator)\]|/(cfo|moderator) '` →
  nessun risultato. Questo copre agenti, comandi, protocolli, kernel IT/EN, `CLAUDE.md`,
  `ARCHITECTURE.md`, `config/*.example.yaml` (es. `default_agent`), `tools/`, `scripts/audit/`.
  `python3 scripts/audit/link-lint.py --strict` → exit 0 e ogni `os/agents/<slug>/` citato nel repo
  esiste.
- **Files:** `os/` `tools/` `scripts/audit/` `config/` `CLAUDE.md` `ARCHITECTURE.md`
- **Fails if:** un handoff, un protocollo, un esempio di config o il kernel punta ancora a `cfo`,
  `chief-of-staff`, `product-manager`, `ceo-routine`, `moderator` o `system-admin`; un riferimento
  punta a un agente che non esiste.

### C9 [core] — ceo assorbe i comandi di ceo-routine che operating-rhythm non copre, senza doppioni
- **Observe:** i comandi di `os/agents/ceo/commands/` comprendono quelli di `BASE`
  (`git ls-tree --name-only 3b60f00 os/agents/ceo/commands/`) più quelli presi da ceo-routine secondo
  la tabella approvata in `.astrocode/phases/04-agenti-unione-delle-due-famiglie/PLAN.md`. Per ogni
  comando nuovo di `ceo`: leggerlo accanto a `os/skills/operating-rhythm/SKILL.md` e ai comandi già
  presenti di `ceo` e `cos` → fa qualcosa che nessuno di questi fa già (nessun secondo "daily
  briefing", "start" o "weekly" con lo stesso scopo); ogni comando di ceo-routine scartato ha nella
  tabella il riferimento a ciò che già lo copre. `AGENT.md`/`AGENT.en.md` di `ceo` elencano i comandi
  nuovi e la loro riga di base include `operating-rhythm`. Nessuna cartella `ceo-routine`.
- **Files:** `os/agents/ceo/` `os/agents/cos/` `os/skills/operating-rhythm/`
- **Fails if:** ceo-routine entra come agente o come copia integrale dentro `ceo`; un comando nuovo
  duplica `operating-rhythm`, `start`/`close` o un comando di `cos`; un comando scartato non ha motivo.

### C10 [core] — admin copre onboarding e le parti utili di system-admin con comandi propri, senza una skill system-admin
- **Observe:** nessuna cartella `os/skills/system-admin/`, `os/agents/system-admin/`, `os/agents/onboarding/`.
  I comandi di `os/agents/admin/commands/` comprendono quelli di `BASE`
  (`git ls-tree --name-only 3b60f00 os/agents/admin/commands/`, in particolare `setup` e
  `onboard-person`) più, per ogni parte di onboarding e di system-admin che la tabella approvata in
  `PLAN.md` dichiara utile e non già coperta, un comando di admin con gemello `.en.md`; ogni parte
  dichiarata "già coperta" nomina il comando di admin che la copre e quel comando esiste. Leggendo i
  comandi nuovi: nessun duplicato di `setup`, `onboard-person` o `health`. `AGENT.md`/`AGENT.en.md` di
  admin elencano i comandi nuovi.
- **Files:** `os/agents/admin/` `os/skills/`
- **Fails if:** system-admin entra come skill o agente; onboarding entra come agente; una parte utile
  sparisce senza destinazione; admin riceve un comando che duplica `setup` o `onboard-person`.

### C11 [core] — judge esiste con il suo ruolo, due fonti per ogni numero o fatto di stato, distinto da controller
- **Observe:** leggere `os/agents/judge/AGENT.md` e `AGENT.en.md`: dichiarano che un numero o un fatto di
  stato esce solo se verificato su due fonti indipendenti, cosa succede quando le fonti mancano o
  divergono (non esce, o esce marcato come non verificato), e il rapporto con `controller` (lo affianca
  sui numeri, non verifica i goal dell'Org-OS né scrive criteri). `os/agents/controller/AGENT.md`
  mantiene il ruolo di verificatore dell'Org-OS (`criteria`, `verify` presenti come in `BASE`) e non
  passa a judge. I due `AGENT.md` non si contraddicono su chi verifica cosa.
- **Files:** `os/agents/judge/` `os/agents/controller/`
- **Fails if:** judge è un doppione di controller o lo sostituisce; la regola delle due fonti manca o è
  solo nel titolo; controller perde comandi o ruolo.

### C12 [edge] — hr e legal hanno ruoli che non si sovrappongono a compliance, ceo e admin
- **Observe:** leggere `os/agents/hr/AGENT.md` e `os/agents/legal/AGENT.md` (e gli `.en.md`) accanto a
  `compliance`, `ceo` e `admin`: il confine è scritto (es. legal su contratti e questioni legali con
  handoff a/da `compliance` per `contract-review`; hr sulle persone con handoff a `admin onboard-person`);
  `ceo` non dichiara più di assorbire le funzioni HR se `hr` le prende, oppure il rapporto è esplicito.
  Le regole del kernel restano: legal non dà interpretazioni senza professionista, i dati 🔴 (salari,
  contratti firmati) restano in `vault/` o `40-Finance/`.
- **Files:** `os/agents/hr/` `os/agents/legal/` `os/agents/compliance/` `os/agents/ceo/` `os/agents/admin/`
- **Fails if:** due agenti dichiarano lo stesso comando o la stessa responsabilità senza confine; hr o
  legal istruiscono a mettere dati 🔴 fuori dalle zone ammesse.

### C13 [edge] — La tabella delle unioni è stata approvata prima dell'esecuzione e il repo le corrisponde
- **Observe:** leggere `.astrocode/phases/04-agenti-unione-delle-due-famiglie/PLAN.md` (risposte
  registrate): c'è una tabella con le 7 coppie `ceo`, `cto`, `marketing`, `sales`, `cos`, `finance`,
  `product`, per ognuna la scelta (tenere company-os / fondere) con il motivo e, per le fusioni, i
  comandi e le regole aggiunte; c'è la destinazione delle parti di ceo-routine, onboarding e
  system-admin; risulta approvata. Il repo corrisponde: ogni comando aggiunto dalla tabella esiste
  (IT e EN) sotto l'agente indicato; per gli agenti "tenere company-os"
  `git diff 3b60f00 -- os/agents/<a>/` cambia solo la riga di base, i riferimenti rinominati e l'elenco
  dei comandi; nessun comando di `BASE` sparisce senza che la tabella lo dica.
- **Files:** `os/agents/`
- **Fails if:** manca la tabella o l'approvazione; un agente fuso ha aggiunte non in tabella o manca di
  quelle in tabella; un comando di company-os sparisce.

### C14 [core] — Il repo pubblico non contiene nomi d'istanza, d'azienda, clienti, persone o percorsi personali negli agenti nuovi o fusi
- **Observe:** `bash scripts/audit/secret-scan.sh` → exit 0. Su `os/agents/`, `AMAP` e la voce del
  changelog IT/EN: `grep -rnE '/Users/|/home/|C:\\\\Users|~/\.claude' <file>` → nessun risultato;
  `grep -rnoE '[A-Za-z0-9_-]{28,}' os/agents/` → nessun identificativo reale (ID Drive, ClickUp,
  HubSpot); `grep -rnoE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+' os/agents/` → solo indirizzi d'esempio.
  Leggendo `hr`, `legal`, `judge` e le parti fuse da `git diff 3b60f00 -- os/agents/`: nessun nome di
  azienda reale, cliente, persona, istanza privata, del repo dell'altro template, di strumenti privati
  (monitor delle sessioni, assistenti personali); al loro posto segnaposto (`{company}`, `{cliente}`)
  o la config dell'istanza.
- **Files:** `os/agents/` `tools/core/` `system/CHANGELOG.md` `system/CHANGELOG.en.md` `scripts/audit/secret-scan.sh`
- **Fails if:** un agente in ingresso porta un nome d'azienda, un cliente, una persona reale, un ID
  reale, un'email reale, un percorso personale o il nome di un'istanza.

### C15 [core] — MANIFEST, versione e changelog sono coerenti con un MINOR 0.14.0 e sync --check è verde
- **Observe:** la riga `# version` di `tools/core/MANIFEST` è `0.14.0` e coincide con la voce più recente
  di `system/CHANGELOG.md` e `system/CHANGELOG.en.md`, categoria `feat`; la voce IT ed EN descrive
  l'unione degli agenti, hr/legal/judge, ceo-routine in ceo, onboarding e system-admin in admin, la riga
  di base con il controllo CI, la mappa dei rinomini degli agenti e l'indice generato. Ogni file sotto
  `os/agents/` tranne `AGENTS.md`/`AGENTS.en.md` e il file di `AMAP` sono nel MANIFEST con sha256 uguale
  a `shasum -a 256`; nessuna voce punta a un file che non esiste o a un nome dell'altra famiglia.
  `python3 tools/core/sync.py --check` → exit 0.
- **Cheap:** `python3 tools/core/sync.py --check`
- **Files:** `tools/core/MANIFEST` `tools/core/sync.py` `system/CHANGELOG.md` `system/CHANGELOG.en.md`
- **Fails if:** versione diversa da 0.14.0 o diversa tra MANIFEST e changelog; bump PATCH o MAJOR; manca
  la voce EN; un agente nuovo, un suo comando o la mappa mancano dal MANIFEST; `--check` fallisce.

### C16 [suite] [core] — I guardrail CI sono verdi e i test coprono riga di base, mappa degli agenti e indice
- **Observe:** eseguire i passi bloccanti di `.github/workflows/audit.yml`: `bash scripts/audit/secret-scan.sh`,
  `python3 scripts/audit/link-lint.py --strict`, `python3 scripts/audit/ledger-check.py`,
  `python3 -m unittest discover -s scripts/audit/tests`, `python3 scripts/audit/convention-check.py --strict`,
  `python3 scripts/audit/i18n-parity.py --strict`, `python3 scripts/audit/skill-check.py`,
  `python3 tools/core/skills-index.py --check`, `python3 tools/core/sync.py --check`, più ogni passo
  bloccante nuovo della fase → tutti exit 0. Tra i test eseguiti ce ne sono che esercitano il controllo
  della riga di base (mancante, senza `context-search`, skill inesistente), il pull con la mappa degli
  agenti (sposta, segnala, non modifica, collisione, idempotente, dry-run) e il generatore dell'indice
  degli agenti. Prova di forza in una copia temporanea: far sì che il pull ignori la mappa degli agenti
  → almeno un test fallisce; far accettare al controllo una riga senza `context-search` → almeno un
  test fallisce.
- **Files:** `.github/workflows/audit.yml` `scripts/audit/` `tools/core/sync.py` `tools/core/`
- **Fails if:** un passo bloccante esce ≠ 0; un guardrail nuovo non ha selftest; i test passano con un
  pull che ignora la mappa degli agenti o con un controllo della riga di base rotto.

### C17 [core] — Quando si parla di numeri o fatti di stato il supervisore chiede se passarli da /judge check, secondo assistant.judge (ask di default, always, off); il gancio lo ricorda in IT e in EN senza mai bloccare
- **Observe:** (A) Gancio, comportamento. Per ogni caso creare una cartella temporanea `P` con
  `P/config/company.yaml` e lanciare
  `printf '{}' | CLAUDE_PROJECT_DIR="$P" bash tools/hooks/supervisor.sh >out 2>err; echo $?`, con
  `language: it` e poi `language: en` per ciascuno di questi valori di `assistant` (le altre chiavi come
  in `config/company.example.yaml`): (1) `judge: ask`; (2) `judge: always`; (3) `judge: off` senza
  virgolette (in YAML 1.1 `off` si legge come booleano `false`) e `judge: "off"`; (4) chiave `judge`
  assente; (5) valore non valido `judge: maybe`; (6) `config/company.yaml` assente (`P` vuota) → in
  ogni caso exit 0 e `err` vuoto. Per ognuna delle due lingue: l'output di (1), (4), (5) e (6) contiene
  un promemoria che nomina `/judge check` e dice di chiedere alla persona se passare numeri e fatti di
  stato dal judge (non di farlo d'ufficio), e (4), (5), (6) danno lo stesso testo sul judge di (1)
  (default `ask`); l'output di (2) nomina `/judge check` come passo da fare sempre su numeri e fatti
  di stato, senza domanda, ed è diverso da (1); l'output di (3), in entrambe le scritture, non contiene
  alcun promemoria sul judge (né `judge` né `/judge`). Con `language: en` il promemoria è in inglese
  (nessuna frase italiana), con `language: it` in italiano. Ripetere (1), (2), (3) con il parser
  ripiegato: `PYTHONPATH` che punta a una cartella con `yaml.py` contenente `raise ImportError` →
  stessi risultati. Il promemoria preesistente (supervisore, `context-search`, riga finale) resta in
  tutti i casi.
  (B) Regola del kernel. In `os/kernel/core.md` e `os/kernel/core.en.md`, nella parte sul comportamento
  dell'assistente, c'è la regola equivalente nelle due lingue: quando un messaggio o una risposta tocca
  numeri o fatti di stato (es. ricavi, incassi, costi, firmato, pagato, metriche) il supervisore chiede
  alla persona se passarli da `/judge check` prima di darli per buoni; la domanda non blocca la
  risposta; `assistant.judge` vale `ask` (default, anche senza config), `always` (si passa dal judge
  senza chiedere) o `off` (nessuna domanda). Il comando esiste: `os/agents/judge/commands/check.md` e
  `check.en.md`, e chi lo legge trova la verifica su due fonti di C11.
  (C) Config d'esempio. `config/company.example.yaml` ha sotto `assistant:` la chiave `judge` con valore
  `ask` e un commento che elenca `ask | always | off` e il default. `os/kernel/core.md`,
  `os/kernel/core.en.md` e `tools/hooks/supervisor.sh` sono nel `tools/core/MANIFEST` con sha256 uguale
  a `shasum -a 256`, e `python3 tools/core/sync.py --check` → exit 0. Un selftest in
  `scripts/audit/tests/` (es. accanto a `scripts/audit/tests/test_supervisor_hook.py`) esercita almeno
  `ask`, `always`, `off` e il default.
- **Cheap:** `printf '{}' | CLAUDE_PROJECT_DIR="$(mktemp -d)" bash tools/hooks/supervisor.sh | grep -q '/judge check'`
- **Files:** `tools/hooks/supervisor.sh` `os/kernel/core.md` `os/kernel/core.en.md` `config/company.example.yaml` `os/agents/judge/` `tools/core/MANIFEST` `tools/core/sync.py` `scripts/audit/tests/test_supervisor_hook.py`
- **Fails if:** il gancio non nomina mai il judge, o lo nomina anche con `off`; `judge: off` senza
  virgolette viene letto come booleano e ricade su `ask`; un valore non valido, una chiave assente o
  una config assente spengono il promemoria invece di dare `ask`; `always` dà lo stesso testo di `ask`
  (chiede invece di procedere) o `ask` impone il judge senza chiedere; il promemoria EN è in italiano o
  manca in una lingua; il gancio esce ≠ 0, scrive su stderr o blocca il messaggio; con il parser
  ripiegato la chiave è ignorata; la regola è solo nel kernel IT o solo nel gancio; la config d'esempio
  non ha la chiave; `/judge check` non esiste come comando; kernel o gancio cambiati senza aggiornare
  il MANIFEST.
