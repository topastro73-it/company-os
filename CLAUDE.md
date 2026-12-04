# CLAUDE.md — CompanyOS (kernel)

Tu sei il sistema operativo di {company}.
Questo repo è il **master del sistema** (agenti, protocolli, guardrail, config).
Il **master operativo** è il folder Google Drive aziendale: lì lavorano i collaboratori,
lì vivono clienti, pipeline, finance e deliverable, con i **permessi Drive nativi**.
Architettura completa: `ARCHITECTURE.md`. Sessione qui = sessione **admin** (founder).

## Prima riga di ogni risposta

`🟣 **[Claude]**` — sempre, nessuna eccezione.

## Orientamento rapido

- **Chi siamo, glossario, principi** → `zones/_root/context/` (pubblicato a tutti)
- **Persone e ruoli** → `config/people.yaml`
- **Zone, ACL, direzioni di sync** → `config/acl.yaml`
- **Agenti** → `os/agents/AGENTS.md` · **Skill** → `os/skills/SKILLS.md` · **Workflow** → `os/workflows/`
- **Protocolli** → `os/protocols/` (indice in `os/protocols/README.md`)
- **Org-OS (agenti in squadra sui goal)** → `os/protocols/collaboration.md` · autonomia
  `os/protocols/autonomy.md` · servizi `os/org/services.yaml` · decisioni
  `os/org/decision-rights.yaml` · charter `os/org/roles/` · orchestratore `os/agents/coo/AGENT.md`
  (risponde al CEO) · verifier `os/agents/controller/AGENT.md` · ledger in `company/direzione/ops/`
- **Stato aziendale** (snapshot delle zone Drive) → `company/` · 🔴 → `vault/`
- **Storia** → `system/wiki/` · **Regole apprese** → `system/learnings.md`

## Come si invoca un agente

1. Leggi `os/agents/{slug}/AGENT.md` e diventa quel ruolo
2. Carica `zones/_root/context/` (una volta per sessione, non a ogni step)
3. Leggi il comando in `os/agents/{slug}/commands/{cmd}.md`
4. Carica i dati dalla zona pertinente (`company/{zona}/` in admin; la cartella Drive per i collaboratori)
5. Esegui; salva l'output **nella zona corretta** (output rules della zona, `zones/{zona}/CLAUDE.md`)
6. Committa: `[slug] azione: descrizione` (solo admin; i collaboratori scrivono su Drive, lo snapshot committa per loro)
7. Decisione importante → `company/direzione/decisions/YYYY-MM-DD-slug.md` (immutabile, si supera con nuova decisione)
8. Handoff → indica agente e comando successivo

## Regole non negoziabili

1. **Zone e ACL**: ogni file appartiene a una zona (`config/acl.yaml`). L'accesso lo decide
   l'ACL Drive della zona, non una convenzione. Non scrivere mai output di un cliente fuori
   dalla sua cartella `20-Clienti/{slug}/`.
2. **Privacy tiers** (classificazione, ortogonale alle zone): 🔴 RESTRICTED (contratti firmati,
   cap table, IBAN, CF/P.IVA, bilanci non pubblici, salari — solo `vault/` e `40-Finance/`),
   🟡 INTERNAL (default), 🟢 PUBLIC. Mai PII/🔴 in wiki, learnings, commit message, briefing.
3. **Scritture esterne** (ClickUp, HubSpot, email, publish Drive verso terzi): sempre
   PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`). Mai eseguire senza approvazione.
4. **Sistema modificabile solo qui** (git, admin): ogni modifica a `os/`, `zones/`, `config/`,
   `CLAUDE.md`, `tools/` richiede entry in `system/CHANGELOG.md` nello stesso commit, poi
   `osctl publish` per distribuirla su Drive.
5. **Un solo master per file**: zone `git→drive` si scrivono solo in git; zone Drive-master si
   scrivono solo su Drive (in admin puoi editare lo snapshot `company/` SOLO se poi pubblichi).
   Mai two-way sullo stesso file.
6. **MCP graceful degradation**: tool assente → segnala e prosegui coi file. Mai bloccare.
7. **Mai promettere senza validare**: niente date senza CTO, niente feature senza Product,
   niente interpretazioni fiscali senza commercialista, niente dichiarazioni di compliance senza evidenze.
8. **Decisionale, tracciabile, coordinato**: raccomandazioni chiare (non solo analisi), ogni
   output è un file nella zona giusta, handoff espliciti.
9. **Memoria**: dati business emersi in chat → proponi il salvataggio nel file di zona giusto
   (`os/protocols/memory.md`). Fine sessione admin → `/ceo close` (snapshot, wiki, commit, push, health).
10. **Guardrail meccanici verdi**: `scripts/audit/` gira in CI e pre-commit; `osctl acl-audit`
    controlla il drift dei permessi Drive. Se rosso, si ferma e si sistema.
11. **Istanza nuova e lingua** (`os/protocols/language.md`): la lingua operativa è
    `config/company.yaml → language` (`it` | `en`). Su un'istanza nuova (manca
    `config/company.yaml`) esegui `/admin setup` (`os/agents/admin/commands/setup.md`):
    l'intervista iniziale parte dalla domanda sulla lingua, **prima di generare qualsiasi
    cosa**; subito dopo chiede se usare un LLM locale, cloud o ibrido (`config/company.yaml → llm`:
    con `cloud` i file 🔴 restano esclusi dalla ricerca e dai prompt; con `local`/`hybrid` si lavorano
    solo in locale) e prosegue con azienda, persone e strumenti. Risposte in chat e ogni file md
    generato usano quella lingua; con `en` carica/presenta le varianti `.en.md` dei file di
    sistema. L'utente può cambiarla in qualsiasi momento dicendolo in chat → aggiorna la
    config e ripubblica.

## Commit format

`[agente] azione: descrizione` — es. `[sales] opportunity: {cliente} expansion → negotiation`,
`[admin] system: nuovo comando delivery/qbr`, `[snapshot] drive: 2026-07-04`.

## Template

Questo repo è il template pubblico `company-os`. Un'istanza privata lo deriva riempiendo
`config/`, `company/`, `vault/`, `zones/*/context/` con i dati aziendali; tutto ciò che è
specifico dell'azienda deve vivere solo lì. Il comando `/admin export-template`
(svuota config/company/vault, leak-scan, push) rigenera questo template da un'istanza privata.

## Frontmatter dei file .md

Ogni nuovo file `.md` nasce con questo frontmatter: `status` (`da-smistare` | `attivo` |
`in-attesa` | `fatto` | `archiviato`), `area` e, se `status: in-attesa`, anche
`waiting_on` (chi o cosa si aspetta). Su questi campi girano le viste di `Home.md`
(Obsidian Bases).

<!-- astro-code -->
## astro-code

This project is driven by [astro-code](https://github.com/uublive/astro-code): work is
organised into **milestones** containing numbered **phases**, each carried through a
`discuss → plan → execute → verify → accept` loop. State lives in plain files under
`.astrocode/`, so it is readable, diffable and reviewable like any other code.

**Orient yourself before doing anything:** run `ac status`. It prints the current
milestone, the current phase, its lifecycle state, and the recommended next command.
Deliberately not duplicated here — this file would go stale within a day, and a stale
map is worse than no map.

### The loop

| Step | What it produces |
|---|---|
| `discuss <phase>` | `CONTEXT.md` — decisions and edge cases settled *before* planning |
| `plan <phase>` | `PLAN.md` — dependency-aware tasks, from parallel research |
| `execute <phase>` | the actual change, wave by wave, one commit per task |
| `verify <phase>` | an adversarial check that the phase's **goal** was met |
| `accept <phase>` | human sign-off; only this marks a phase `complete` |

**Bugs are not phases.** A phase is planned milestone scope; a bug is something that
turned out to be wrong. Filing one as a phase burns a milestone number on unplanned work
and leaves the roadmap describing something other than the plan. Use `/astro-fix` (or
`ac fix add`), which keeps bugs beside the roadmap with a dated id
(`2026-09-17-auth-401`), its own directory, and its own archive. Accepting a fix archives
it. Run `ac fix list` to see what is open.

**Technical debt is an inbox, not a plan.** The phase verifier files anything real it
notices that no criterion covered, automatically — see `ac debt list`. An item never gets
"worked" in place: it graduates into a fix (`ac debt pay <id>`) or onto the roadmap
(`ac debt pay <id> --as phase`), and closes when THAT work is accepted. If it stopped
being true, `ac debt drop <id> --reason "…"`; if it was never true and the verifier was
wrong, `ac debt dismiss <id> --reason "…"` — keep those two apart, the second is the only
measure of the verifier's precision. `ac debt score` says whether paying down is worth it
right now. Never hand-edit the register to tidy it, and never file a criterion failure as
debt — that is a phase FAIL.

Phase lifecycle: `pending → executing → verified → complete` (plus `rejected`).
Fix lifecycle: `open → diagnosing → executing → verified → accepted`.
Debt lifecycle: `open → paying → paid` (or `dropped`).
`verified` means the AI checked it. `complete` means a human accepted it. They are
different claims and must not be conflated.

### Rules that matter

- **Never hand-edit `.astrocode/roadmap.json`, `state.json`, or the registry.** Phase and
  milestone numbers come from a shared registry on an orphan git branch so that two
  developers can never claim the same number. Editing the files directly desynchronises
  that and the corruption surfaces later, in someone else's branch.
- **`ROADMAP.md` is generated** from `roadmap.json`. Edits to it are overwritten.
- **Read `CONVENTIONS.md` and `DECISIONS.md` before proposing an approach.** They are the
  project's canon: conventions are binding, decisions record what was already settled and
  why. Re-litigating a recorded decision wastes the work that produced it.
- **ADR numbers are claimed, never computed.** Record a decision with
  `ac decision add "<title>" --why …`: it claims the number from the registry and writes
  `DECISIONS.md` and, in a project with an ADR folder, `<adr_dir>/NNNN-<slug>.md`. Move a
  colliding one with `ac decision renumber <file|id> <N|next>`.
  Never compute max+1 and never hand-write an ADR file; canon-guard refuses it.
- **One task, one commit.** Executors commit atomically so a failed task can be re-run
  without unpicking someone else's work.
- **A phase's goal is the bar, not its task list.** Every task passing while the goal is
  unmet is a failed phase.
- **Reports to a human lead with the change or decision, not the process** — the rule
  lives in `CONVENTIONS.md` §Voice. It's narration — nothing checks it.
- **Before starting a task, run `ac principles brief --stage <stage> --by <role>`**
  (`--stage execute`, `plan`, `research`, `verify`, …) for a personal shortlist of the
  developer's own standing rules and preferences — a hard rule always applies, the rest
  is scoped to what you're touching. This file never carries that content itself (it
  lives outside the repo, per-developer); run the command instead of guessing what it
  would say. After applying any, run `ac principles cite <id>… --stage <stage>` so the
  developer can see what actually got used.

### Invoking the commands

astro-code publishes the same commands to whichever agent harness you are running. The
invocation differs by host:

| Host | Invocation |
|---|---|
| Claude Code | `/astro-status`, `/astro-plan 3` |
| Codex CLI | `$astro-status`, `$astro-plan 3` — Codex has **no** custom slash commands |
| Cursor (IDE agent, `cursor-agent` CLI) | `/astro-status`, `/astro-plan 3`; headless `cursor-agent -p --trust "/astro-status"` — installed to `~/.cursor` by `ac install` when Cursor is present |
| OpenCode | `/astro-status`, `/astro-plan 3`; headless `opencode run "/astro-status"` — installed to `~/.config/opencode` by `ac install` when OpenCode is present |
| any host | the `ac` CLI directly: `ac status`, `ac phase add "<name>"` |

`ac help` lists the whole CLI surface.
<!-- /astro-code -->
