<!-- astro-discuss: captured -->
# Fase 3 — Skill: una versione unica, frontmatter e ambito

## Obiettivo

Il template ha una sola versione di ogni skill: per le 22 skill comuni ai due template si tiene la
migliore (o una fusione), entrano le skill generiche dell'altro template e `publish-to-drive`, e ogni
skill del core ha il frontmatter `name`, `description`, `ambito` nel formato aperto delle skill, così
Claude Code la carica da sola. L'ordinamento per ambito è un campo, non una struttura di cartelle.

## Stato di partenza (verificato il 2026-12-04, confronto in sola lettura)

- 22 skill comuni ai due template, con differenze da 2 righe (gmail, spreadsheets) a oltre 100
  (customer-success, investor-relations, opportunity-management) fino a 364 (clickup);
  `presentations` ha 13 file in company-os e 1 nell'altro template.
- 9 skill solo nell'altro template: analysis, b2b-saas, communication, content-library,
  data-metrics, naming-strategist, notebooklm, personal-todo, system-admin. `publish-to-drive`
  esiste solo in alcune istanze.
- 2 skill solo in company-os: operating-rhythm, ricerca-contesto.
- Quasi nessuna skill ha `name`/`description`: in company-os solo `ricerca-contesto`.
- Claude Code carica le skill solo da `.claude/skills/`: il frontmatter in `os/skills/` non basta.

## Decisioni (Andrea, 2026-12-04)

1. **Versione migliore per confronto, approvata (1A).** Per ogni coppia delle 22 un agente confronta
   e propone: tenere company-os, tenere l'altra, oppure fondere (base + aggiunte utili dell'altra).
   Il piano contiene la tabella delle 22 scelte con il motivo; Andrea la approva prima
   dell'esecuzione.
2. **Skill che entrano dall'altro template (2A):** analysis, b2b-saas, communication,
   content-library, data-metrics, naming-strategist, notebooklm, più `publish-to-drive` presa
   dall'istanza con la versione migliore e ripulita. Fuori: `personal-todo` (organizzazione
   personale, non aziendale) e `system-admin` (si sovrappone all'agente admin: si valuta in fase 4).
3. **`ambito` a lista chiusa con controllo bloccante in CI (3A):** `scrittura`, `organizzazione`,
   `sistema`, `vendite`, `finanza`, `prodotto-dati`, `compliance`, `strumenti`. Un valore fuori
   lista o mancante in una skill del core fa fallire la CI.
4. **Frontmatter in doppia lingua (4, correzione di Andrea):** `name` uguale al nome della cartella;
   `description` completa in due lingue, italiano e inglese, entrambe intere (non solo le frasi
   d'innesco), in `SKILL.md`. `SKILL.en.md` resta la versione inglese del corpo, con lo stesso
   frontmatter.
5. **Caricamento in Claude Code con un helper (5A):** `tools/hooks/link-skills.py` crea in
   `.claude/skills/` un link per ogni skill di `os/skills/` e `os/local/skills/`; lo lanciano
   `/admin setup` e il pull notturno; i link sono dell'istanza, fuori dal MANIFEST; su Windows senza
   link, copia.

6. **Indice `SKILLS.md` generato** dal frontmatter da uno script, aggiornamento controllato in CI;
   resta fuori dal MANIFEST (nelle istanze elenca anche le skill locali).
7. **Skill in ingresso complete e pulite:** ricevono `.en.md` e vengono ripulite da nomi d'azienda e
   dati d'istanza prima di entrare.
8. **Cartelle interne** (`references/`, `commands/`, `assets/`) seguono la versione scelta; le parti
   fuse dall'altra versione vanno in `references/`.
9. **Confine con la fase 4:** solo skill. `AGENT.md` e la riga "Skill di base" restano alla fase 4;
   qui si aggiornano negli altri file soltanto i riferimenti ai nomi rinominati (decisione 10).
10. **Tutte le skill rinominate in inglese, con nomi esplicativi (correzione di Andrea).** Ogni
    cartella prende un nome inglese che dica cosa fa la skill (es. `admin-controllo` → un nome
    inglese descrittivo); `name` nel frontmatter coincide. Ogni riferimento per percorso (agenti,
    comandi, protocolli, kernel, gancio, test, indici, export, MANIFEST) si aggiorna nello stesso
    commit della rinomina. La tabella dei nuovi nomi sta nel piano, insieme alle 22 scelte, e
    Andrea la approva prima dell'esecuzione.
11. **Description entro 1024 caratteri:** due testi completi ma brevi (circa 500 caratteri
    ciascuno, italiano e inglese); controllo in CI che fa fallire una skill del core sopra 1024.
    I dettagli vanno nel corpo.

12. **Anche `ricerca-contesto` si rinomina** (conferma di Andrea, riportata dall'assistente del
    progetto): prende un nome inglese esplicativo come le altre; kernel, gancio, test e config
    d'esempio si aggiornano nello stesso commit.
13. **Mappa dei rinomini per le istanze:** il core porta un file con la mappa vecchio nome → nuovo
    nome; il pull la usa per spostare le cartelle delle skill rinominate nell'istanza e per
    segnalare (senza modificarli) i riferimenti locali ai vecchi nomi, così la migrazione non rompe
    niente.

## Conseguenze fuori dal repo

- Un sistema personale e un assistente esterno usano il nome `ricerca-contesto`, e un monitor delle
  sessioni conta le skill per nome: vanno allineati dopo il merge (li allinea Andrea, fuori da
  questa fase).

## Domande aperte

- Nessuna. Le tabelle (22 scelte e nuovi nomi) si approvano nel piano.

## Vincoli

- Repo pubblico: il confronto con l'altro template e le istanze è in sola lettura; nei file del
  template niente nomi d'istanza, nomi d'azienda, clienti o percorsi personali.
- Bilinguismo IT/EN, guardrail CI verdi, `sync.py --check` verde, MANIFEST e versione coerenti.
