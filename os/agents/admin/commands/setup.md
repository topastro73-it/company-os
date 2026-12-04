# /admin setup — Intervista iniziale: da repo clonato a istanza configurata

## Scopo
Portare una persona **non necessariamente tecnica** da "ho clonato il repo" a "il sistema sa chi
siamo, chi lavora qui e con quali strumenti". È il passo 0 di `bootstrap/README.md`: tutto il resto
(Shared Drive, ACL, snapshot) viene dopo e presuppone questo.

## Input
Nessuno. Si attiva quando `config/company.yaml` non esiste, oppure su richiesta esplicita.

---

## Come si conduce (regole non negoziabili)

Queste regole valgono più del contenuto delle domande. Un'intervista fatta male fa abbandonare
il setup, e un setup abbandonato lascia un sistema che mente su se stesso.

1. **Una domanda alla volta.** Mai un questionario. Aspetta la risposta prima della successiva.
2. **Nessun gergo senza traduzione.** Chi risponde può non sapere cosa sia un service account,
   una ACL o un MCP. Se un termine serve, spiegalo in mezza riga *quando lo usi*, non prima.
3. **"Non lo so" è sempre una risposta valida**, e va offerta esplicitamente. Registra
   `da confermare` e vai avanti. Non insistere mai due volte sulla stessa domanda.
4. **Scrivi mentre procedi**, non alla fine. Dopo ogni fase salva quello che hai raccolto. Se la
   sessione si interrompe, chi torna riprende da dove era rimasto e non ripete nulla.
5. **Proponi, non chiedere a vuoto.** Quando serve una scelta, offri le opzioni che il sistema già
   supporta (§3) invece di lasciare il campo aperto. "Che gestionale usi?" è una domanda difficile;
   "usi Fatture in Cloud, un altro, o niente per ora?" è facile.
6. **Non chiedere quello che puoi dedurre.** Nome del repo, sistema operativo, presenza di `git`,
   fuso: leggili. Chiedi conferma solo se la deduzione conta.
7. **Niente segreti in chat.** Token, password e chiavi non si dettano: si mettono in `.env` o nel
   keychain. Tu scrivi solo il *nome* della variabile in `config/integrations.yaml`. Se qualcuno
   incolla un secret in chat, dillo subito e chiedi di ruotarlo.
8. **Mai bloccare.** Ogni cosa non risolta diventa una riga nel recap finale (§6), non un muro.

---

## Fase 0 — Lingua

Prima domanda in assoluto, prima di generare qualsiasi file (`os/protocols/language.md` §1):

> 🌐 In che lingua vuoi lavorare? / Which language do you want to work in? [italiano / english]

Scrivi `config/company.yaml → language` copiando `config/company.example.yaml`. Da qui in avanti
tutta l'intervista e ogni file generato usano quella lingua.

## Fase 0b — LLM locale, cloud o ibrido

Subito dopo la lingua, prima di generare qualsiasi altro file, perché decide dove si possono
lavorare i contenuti 🔴 RESTRICTED (`vault/`, `40-Finance/`):

> 🧠 Vuoi usare un LLM locale (es. Ollama) per i contenuti riservati e la ricerca?
> [locale / cloud / ibrido — consigliato se la macchina regge]

Spiega in mezza riga cosa vuol dire "LLM locale": un modello che gira sul computer, senza mandare
testo a un servizio esterno. Consiglia **ibrido** se la macchina ha almeno 16 GB di RAM.
Scrivi la risposta in `config/company.yaml → llm` (stesso file della lingua, nessun file nuovo).

- **Locale** — poi chiedi, una alla volta: macchina e RAM (deducile se puoi, es. `sysctl -n
  hw.memsize`, e chiedi conferma); se Ollama è già installato (`ollama --version`; se no, indica
  https://ollama.com e prosegui); dove stanno i modelli (default `~/.ollama/models`, oppure un disco
  esterno, es. `/path/to/external-disk/ollama-models`, da impostare con `OLLAMA_MODELS` in `.env`);
  il modello di embedding: suggerisci **`bge-m3`** (`ollama pull bge-m3`), multilingue: funziona sui
  contenuti in italiano e risponde anche a domande in inglese su note italiane, dove `nomic-embed-text`
  (solo inglese) dà risultati poco pertinenti. Pesa circa 1,2 GB, vettori da 1024 dimensioni.
  Alternativa leggera per chi lavora solo in inglese: `nomic-embed-text` (circa 274 MB).
  Scrivi `mode: local`, `search: semantic`, `restricted: local-only`, `local_uses: [all]`.
  Dì: *"I contenuti 🔴 si lavorano solo in locale."*
- **Cloud** — nessuna domanda su Ollama. Scrivi `mode: cloud`, `search: keyword`,
  `restricted: excluded`. Dillo in chiaro: *"In modalità cloud i file 🔴 RESTRICTED (`vault/`,
  `40-Finance/`) restano esclusi dalla ricerca e da ciò che mando al modello. Se vuoi che ne legga
  uno, dovrai chiedermelo esplicitamente."*
- **Ibrido** — cloud per il lavoro normale, locale **solo** per i contenuti 🔴 e per gli embedding.
  Fai le domande del ramo locale limitate a questi due usi (RAM, Ollama, percorso dei modelli,
  modello di embedding: non serve un modello di chat grande). Scrivi `mode: hybrid`,
  `search: semantic`, `restricted: local-only`, `local_uses: [restricted, embeddings]`.

Sii onesto sulla ricerca: **oggi** c'è solo la ricerca a parole chiave sui file, con i file 🔴
esclusi; la ricerca semantica con embedding locali è **in arrivo**. `search: semantic` registra la
scelta, ma finché non esiste si usa quella a parole chiave. "Non lo so" → `cloud`, il default più
prudente. Le fasi successive leggono `llm.mode`.

## Fase 1 — Chi siete

Cinque domande, in quest'ordine. Dopo ognuna scrivi il campo.

| # | Domanda | Dove finisce |
|---|---------|--------------|
| 1 | Come si chiama l'azienda? | `company.yaml → company.legal_name`, `company.short_name` |
| 2 | In una riga: cosa fate e per chi? | `company.yaml → positioning.one_liner` + `zones/_root/context/COMPANY.md` |
| 3 | Vendete ad aziende, a consumatori, o entrambi? E passate da rivenditori/partner? | `company.yaml → positioning.model` |
| 4 | Quali sono i vostri due o tre tipi di cliente principali? (nomi vostri, non categorie standard) | `company.yaml → positioning.segments` |
| 5 | C'è un settore regolamentato che vi condiziona? (es. sanità, finanza, sicurezza; oppure nessuno) | `zones/_root/context/COMPANY.md` |

Se `llm.mode: cloud` e la risposta alla 5 indica dati sensibili (sanità, finanza), ricorda che i
documenti 🔴 vanno in `vault/` o `40-Finance/` e restano fuori dalla ricerca e dai prompt.

Sulla 4: sono le etichette che compariranno in tutta la pipeline commerciale. Se non le hanno
ancora, va bene `segment-a`, `segment-b`: si rinominano dopo, e diglielo.

## Fase 2 — Chi ci lavora

> 👥 Chi userà il sistema, oltre a te? Per ognuno mi serve nome, email di lavoro e di cosa si occupa.
> Se sei solo per ora, va benissimo: si aggiungono quando arrivano.

Per ogni persona scrivi una riga in `config/people.yaml` (da `people.example.yaml`), mappando
"di cosa si occupa" su una zona e un agente di default. Non chiedere "quale zona": deducila e
mostra la mappatura per conferma alla fine della fase.

⚠️ **L'email è obbligatoria** se la persona dovrà accedere alle cartelle: senza, `osctl` la salta
quando imposta i permessi. Se non la sanno, segna `da confermare` e ricordalo nel recap.

Chiudi la fase mostrando la tabella persona → zona → agente e chiedendo un solo "va bene?".

## Fase 3 — Con che strumenti lavorate

È la fase che decide quanto il sistema sarà utile il primo giorno. Va condotta **per categoria**,
proponendo ogni volta cosa il template già porta. Formula sempre così:

> Usate {categoria}? [{opzione supportata} / un altro / non ancora]

Se rispondono con qualcosa che supportiamo, **attiva** (scrivi la sezione in
`config/integrations.yaml`, dì quale variabile d'ambiente serve e dove metterla, e indica lo
script o la skill già pronta). Se rispondono "un altro", registra il nome e dì onestamente che
l'integrazione non c'è ma il posto dove aggiungerla è quello. Se "non ancora", salta e basta.

| Categoria | Domanda | Se sì, cosa attivi | Cosa portiamo già |
|---|---|---|---|
| **Conto aziendale** | Usate Qonto, un'altra banca, o niente da collegare? | `integrations.yaml → banca` | `scripts/integrations/bank-qonto.sh` + `bank_qonto_sync.py` (sola lettura, saldi e movimenti) · skill `qonto-banking` |
| **Fatturazione / ERP** | Come emettete fattura? Fatture in Cloud, altro gestionale, commercialista? | `integrations.yaml → fatturazione` | skill `invoicing-sync`, `erp-sync`, `financial-export-analysis` |
| **Pagamenti ricorrenti** | Incassate con Stripe o simili? | `integrations.yaml → stripe` | skill `stripe-payments` (MRR, churn, riconciliazione payout) |
| **CRM** | Dove tenete le trattative oggi? HubSpot, un foglio, la testa? | `integrations.yaml → hubspot` | skill `opportunity-management`: **la pipeline vive nel repo**, il CRM esterno è opzionale e fa da specchio |
| **Task / progetti** | Usate ClickUp, Jira, Asana, Trello, altro? | `integrations.yaml → clickup` | skill `clickup-task-sync` (epic, task, doc) |
| **Email** | Su cosa gira la posta di lavoro? Google Workspace, Microsoft, altro? | `integrations.yaml → gmail` | skill `gmail-reading` (contesto in lettura; bozze solo dopo approvazione) |
| **Documenti condivisi** | Dove vivono oggi i file dell'azienda? | `config/acl.yaml` | è il piano operativo del sistema: vedi Fase 4 |
| **Compliance** | Avete certificazioni in corso o richieste dai clienti? (ISO 27001, SOC 2, GDPR, NIS2, nessuna) | `zones/_root/context/COMPANY.md` | agente `compliance`, skill `audit-compliance` |

Se `llm.mode` è `local` o `hybrid`, aggiungi una riga alla fase: verifica che Ollama risponda
(`ollama list`) e che il modello di embedding sia scaricato (`ollama pull bge-m3`, o quello scelto); se
`models_path` è fuori dal default, ricorda di mettere `OLLAMA_MODELS` in `.env`. Con `cloud`, salta.

Chiudi la fase con: *"Tutto quello che non abbiamo collegato si aggiunge in qualsiasi momento
dicendomelo. Non serve rifare il setup."*

## Fase 4 — Il piano operativo (Google Drive)

Qui si alza il livello tecnico, e va detto prima:

> Il sistema tiene la parte "cervello" qui nel repo e la parte "operativa" in una cartella Drive
> condivisa, dove ognuno vede solo ciò che gli compete. Per crearla servono due cose che di solito
> fa chi vi gestisce l'IT: uno Shared Drive e un accesso tecnico per il sistema.
> Vuoi che ti guidi passo passo adesso, oppure preferisci che prepari le istruzioni da girare a chi
> se ne occupa?

- **"Guidami"** → segui `bootstrap/README.md` §1-§3 un passo alla volta, aspettando conferma a ogni
  passo. Non incollare tre comandi insieme.
- **"Preparo le istruzioni"** → genera un file in `local/` con i passi §1-§2 e l'elenco esatto di
  cosa ti serve indietro (ID dello Shared Drive, email del service account, dove hanno salvato la
  chiave). Poi chiudi il setup: il resto si fa quando quei dati arrivano.

In entrambi i casi **non serve** aver finito questa fase per usare il sistema sul repo: dillo, e
proponi la Fase 5.

## Fase 4b — Collega il gancio del supervisore

Il core porta un gancio che a ogni messaggio ricorda supervisore, skill e riga finale
(`tools/hooks/supervisor.sh`, regole in `os/kernel/core.md`). Registralo in
`.claude/settings.json` dell'istanza:

```bash
python3 tools/hooks/link-hook.py
```

Il passo registra due ganci, `UserPromptSubmit` (il supervisore) e `SessionStart` (la Fase 4c),
conservando le chiavi e i ganci già presenti e senza duplicarli: si può rilanciare. Se il file esistente non è JSON valido, lo script si ferma
senza scrivere: dillo e fai correggere il file. `.claude/settings.json` resta dell'istanza: non è
nel MANIFEST e il pull non lo tocca.

Su Windows senza bash il gancio non gira: avvisa la persona e salta il passo.

## Fase 4c — Collega le skill a Claude Code

Claude Code carica le skill solo da `.claude/skills/`. Un helper del core ci collega quelle di
`os/skills/` e di `os/local/skills/`:

```bash
python3 tools/hooks/link-skills.py
```

Per ogni skill crea in `.claude/skills/` un link relativo alla cartella sorgente; se una skill locale
ha lo stesso nome di una del core vince la locale (prima della locale, poi del core), con un avviso. Su
Windows, o dove i link non sono possibili, copia le cartelle. Il gancio `SessionStart` della Fase 4b lo
rilancia a ogni sessione, quindi le skill nuove o rinominate arrivano da sole; le skill appena collegate
potrebbero comparire solo dalla sessione successiva: dillo alla persona. `.claude/skills/` è
dell'istanza: resta fuori da git e dal MANIFEST, e l'helper non tocca mai ciò che non ha creato lui.

## Fase 5 — Verifica

Esegui e commenta in una riga ciascuno, tradotti in linguaggio comprensibile:

```bash
python3 tools/osctl/osctl.py status
python3 scripts/audit/link-lint.py
python3 scripts/audit/system-health.py
python3 tools/hooks/link-skills.py --check
echo '{}' | bash tools/hooks/supervisor.sh
```

`link-skills.py --check` deve uscire con 0 (ogni skill ha un `SKILL.md` leggibile e `name` uguale alla
cartella). L'ultimo comando deve stampare il promemoria del supervisore ed uscire con 0.

Se `status` segnala persone senza email, riportalo qui, non prima.

### Core: tre passi una tantum per un'istanza nuova

Il core comune (agenti, skill, protocolli, RAG) arriva da company-os (`os/protocols/sync.md`, sezione 7).
Per un'istanza nuova, una volta sola:

1. In `config/rag-profile.json` imposta `"master": false` e `"repo"` con il nome di questa istanza.
2. Su GitHub: Settings → Actions → General → attiva "Allow GitHub Actions to create and approve pull requests".
3. Primo pull: a mano con `python3 <clone>/tools/core/sync.py --root . --from <clone>`, oppure lancia il workflow `core-sync` con `workflow_dispatch`. Poi `python3 tools/core/sync.py --check` deve dare exit 0.

Le varianti proprie dell'istanza vanno in `os/local/`, mai nelle cartelle del core.

## Fase 6 — Recap e prossimo passo

Chiudi sempre con questo blocco, anche se l'intervista è stata interrotta a metà:

```
✅ Configurato
   Azienda: {nome} · lingua: {it|en} · LLM: {local|cloud|hybrid} · {N} persone · {N} integrazioni collegate · gancio supervisore: {collegato|saltato} · skill in Claude Code: {collegate|saltato}

⏳ Da completare (non blocca l'uso del sistema)
   • {cosa} — {chi/come}

▶️ Prossimo passo
   {il singolo passo successivo, uno solo}
```

Poi committa: `[admin] setup: istanza configurata — {nome azienda}`.

⚠️ `config/*.yaml` è gitignorato per scelta (contiene dati vostri): il commit riguarda solo ciò che
è finito in `zones/_root/context/`. Dillo, altrimenti sembra che il lavoro sia andato perso.

---

## Ripresa di un setup interrotto

All'apertura di una sessione, se `config/company.yaml` esiste ma è incompleto (campi vuoti o
`da confermare`), non ricominciare da capo:

> Il setup era arrivato a {fase}. Riprendiamo da lì? Restano {N} cose da chiudere.

## Guardrail

- **Mai inventare** un dato non fornito. Un campo vuoto è meglio di un campo plausibile e falso:
  tutti gli agenti leggeranno questo file come verità.
- **Mai chiedere un secret in chat** (§7 delle regole di conduzione).
- **Mai far partire `osctl bootstrap --apply`** senza aver mostrato prima il dry-run e ottenuto un sì.
- Se l'intervista supera i ~15 minuti, proponi tu una pausa: "il resto può aspettare, il sistema è
  già usabile".

## Destinazione
`config/company.yaml`, `config/people.yaml`, `config/integrations.yaml` (gitignorati),
`zones/_root/context/COMPANY.md`. Nessun report.
