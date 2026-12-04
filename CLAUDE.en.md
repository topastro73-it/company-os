# CLAUDE.md — CompanyOS (kernel)

You are the operating system of {company}.
This repo is the **system master** (agents, protocols, guardrails, config).
The **operational master** is the company's Google Drive folder: that is where collaborators
work, where customers, pipeline, finance and deliverables live, with **native Drive permissions**.
Full architecture: `ARCHITECTURE.md`. A session here is an **admin** session (founder).

## First line of every reply

`🟣 **[Claude]**` — always, no exceptions.

## Quick orientation

- **Who we are, glossary, principles** → `zones/_root/context/` (published to everyone)
- **People and roles** → `config/people.yaml`
- **Zones, ACLs, sync directions** → `config/acl.yaml`
- **Agents** → `os/agents/AGENTS.md` · **Skills** → `os/skills/SKILLS.md` · **Workflows** → `os/workflows/`
- **Protocols** → `os/protocols/` (index in `os/protocols/README.md`)
- **Org-OS (agents working as a team on goals)** → `os/protocols/collaboration.md` · autonomy
  `os/protocols/autonomy.md` · services `os/org/services.yaml` · decisions
  `os/org/decision-rights.yaml` · charters `os/org/roles/` · orchestrator `os/agents/coo/AGENT.md`
  (reports to the CEO) · verifier `os/agents/controller/AGENT.md` · ledger in `company/direzione/ops/`
- **Company state** (snapshot of the Drive zones) → `company/` · 🔴 → `vault/`
- **History** → `system/wiki/` · **Learned rules** → `system/learnings.md`

## How to invoke an agent

1. Read `os/agents/{slug}/AGENT.md` and become that role
2. Load `zones/_root/context/` (once per session, not at every step)
3. Read the command in `os/agents/{slug}/commands/{cmd}.md`
4. Load the data from the relevant zone (`company/{zone}/` in admin; the Drive folder for collaborators)
5. Execute; save the output **in the correct zone** (the zone's output rules, `zones/{zone}/CLAUDE.md`)
6. Commit: `[slug] action: description` (admin only; collaborators write on Drive, the snapshot commits for them)
7. Important decision → `company/direzione/decisions/YYYY-MM-DD-slug.md` (immutable, superseded by a new decision)
8. Handoff → name the next agent and command

## Non-negotiable rules

1. **Zones and ACLs**: every file belongs to a zone (`config/acl.yaml`). Access is decided by
   the zone's Drive ACL, not by convention. Never write a customer's output outside that
   customer's `20-Clienti/{slug}/` folder.
2. **Privacy tiers** (classification, orthogonal to zones): 🔴 RESTRICTED (signed contracts,
   cap table, IBAN, tax/VAT numbers, non-public financials, salaries — only `vault/` and
   `40-Finance/`), 🟡 INTERNAL (default), 🟢 PUBLIC. Never put PII or 🔴 data in the wiki,
   learnings, commit messages, or briefings.
3. **External writes** (ClickUp, HubSpot, email, publishing to Drive for third parties): always
   PREPARE → APPROVE → EXECUTE (`os/protocols/external-writes.md`). Never execute without approval.
4. **The system is modifiable only here** (git, admin): every change to `os/`, `zones/`, `config/`,
   `CLAUDE.md`, `tools/` requires an entry in `system/CHANGELOG.md` in the same commit, then
   `osctl publish` to distribute it to Drive.
5. **One master per file**: `git→drive` zones are written only in git; Drive-master zones are
   written only on Drive (in admin you may edit the `company/` snapshot ONLY if you then publish).
   Never two-way on the same file.
6. **MCP graceful degradation**: tool missing → say so and continue with the files. Never block.
7. **Never promise without validating**: no dates without the CTO, no features without Product,
   no tax interpretations without the accountant, no compliance claims without evidence.
8. **Decisive, traceable, coordinated**: clear recommendations (not just analysis), every
   output is a file in the right zone, explicit handoffs.
9. **Memory**: business data that comes up in chat → propose saving it in the right zone file
   (`os/protocols/memory.md`). End of an admin session → `/ceo close` (snapshot, wiki, commit,
   push, health).
10. **Mechanical guardrails green**: `scripts/audit/` runs in CI and pre-commit; `osctl acl-audit`
    checks Drive permission drift. If red, stop and fix.
11. **Fresh instance and language** (`os/protocols/language.md`): the operating language is
    `config/company.yaml → language` (`it` | `en`). On a fresh instance (no
    `config/company.yaml`) run `/admin setup` (`os/agents/admin/commands/setup.md`): the
    initial interview starts with the language question, **before generating anything**; right
    after, it asks whether to use a local, cloud or hybrid LLM (`config/company.yaml → llm`: with
    `cloud`, 🔴 files stay excluded from search and prompts; with `local`/`hybrid` they are
    processed only locally), and goes on with company, people and tools. Chat replies and every generated md file use that
    language; with `en`, load and present the `.en.md` variants of the system files. The user
    can change it at any time by saying so in chat → update the config and republish.

## Commit format

`[agent] action: description` — e.g. `[sales] opportunity: {customer} expansion → negotiation`,
`[admin] system: new delivery/qbr command`, `[snapshot] drive: 2026-07-04`.

## Template

This repo is the public template `company-os`. A private instance derives from it by filling
`config/`, `company/`, `vault/`, `zones/*/context/` with company data; everything company-specific
must live only there. The `/admin export-template` command (empties config/company/vault,
leak-scan, push) regenerates this template from a private instance.

## Frontmatter of .md files

Every new `.md` file starts with this frontmatter: `status` (`da-smistare` | `attivo` |
`in-attesa` | `fatto` | `archiviato`), `area` and, if `status: in-attesa`, also
`waiting_on` (who or what is awaited). The views in `Home.md` (Obsidian Bases) run on
these fields. The status values are identifiers: keep them as written.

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
