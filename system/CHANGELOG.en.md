# Changelog — CompanyOS

Every change to system files (`os/`, `zones/`, `config/`, `CLAUDE.md`, `tools/`) requires
an entry here in the same commit. Categories: `feat` / `change` / `fix` / `breaking` / `refactor`.
Semver. After merging a system change → `osctl publish` to distribute it to Drive.

## [0.14.3] — change: context search looks everywhere before asking for a fact

- change(skills): `context-search` (IT/EN) extends step 1 and the answer. If the question is about a fact of the person you work with (link, name, number, date, where a file is, who someone is, what was decided) and the RAG does not find it, grep all the nearby portfolio repos, including the parts that copies and snapshots do not carry, then the external sources. A command that fails or comes back empty because of an error does not count as "not there". Ask only after that, and the question says where you searched; this also holds for facts missing mid-task. It comes from a real case: a link asked of the user that appeared hundreds of times in a nearby repo's marketing. Instances get it with the next core pull.

## [0.14.2] — fix: the RAG treats only root `local/` as 🔴, `os/local/` is indexed

- fix(rag): the fixed pattern in `tools/rag/profile.py` marked every `local/` folder at any depth as 🔴, so `os/local/` (instance variants: rules and agents, not restricted data) stayed out of every instance's index and the profile could not undo it. Now `local/` is 🔴 (and always excluded) only at the repo root, where the gitignored personal scratch lives; `vault/` stays 🔴 at any depth. Docstrings of `profile.py` and `privacy.py` and the RAG README updated; new tests for `os/local/`.

## [0.14.1] — fix: alignments for agents, the compliance zone and core tools

- fix(agents): `legal` no longer treats personal data as 🔴 (kernel rule 2): 🔴 is only the kernel's list in `vault/`, `40-Finance/` and `70-Contratti-Riservati/`; personal data follows the normal privacy rules. The 0.14.0 entry states the final model once.
- fix(zones): `zones/compliance/CLAUDE.en.md` lists the `legal/` folder (written by the `legal` agent) and no longer says the CEO writes there in the legal role.
- fix(hooks): the fallback parser in `supervisor.sh` reads `supervisor`, `language` and `judge` only as direct children of `assistant:`, not nested keys (for example `assistant.models.supervisor`).
- fix(core): the pull restores the exec bit of executable files even when content is unchanged and no longer prints the renamed-agents header when there are no moves.
- fix(skills): `SKILLS.en.md` links each skill's `SKILL.en.md` (the IT index keeps `SKILL.md`); `link-skills.py` does not link a skill whose frontmatter `name` differs from its folder (warning, exit 0; exit 1 with `--check`).
- fix(osctl): `export-template` does not use the placeholders of `company.example.yaml` as deny terms when `config/company.yaml` is missing.

## [0.14.0] — feat: one set of agents for both families, base skills and agent rename map

- feat(agents): `os/agents/` has 15 agents, each with `AGENT.md` and `AGENT.en.md`. The seven pairs
  with the same role are merged by comparison (the company-os version is kept and only missing generic
  commands are added): `ceo` absorbs the useful commands of the daily operating coach (`pending`,
  `priorities`, `reflect`, `skip`), `cos` gains `decision-review`, `product` gains `roadmap-review`,
  `competitive-analysis` and `write-epic`, `cto` gains `tech-debt-review`, `marketing` gains
  `campaign-brief` and `seo-analysis`, `sales` gains `pricing-quote`, `objection-handler`,
  `competitive-battlecard` and `pipeline-review`, `finance` gains `burn-analysis`, `scenario-analysis`,
  `unit-economics`, `financial-model`, `budget-review` and `pricing-model`, `admin` gains `checkpoint`
  and `rollback`. Three new agents come in: `hr` (organisation, culture, hiring profiles; compensation
  stays 🔴 in `vault/`), `legal` (privacy, intellectual property, terms of service, legal risk) and
  `judge` (a number or a status fact goes out only when verified on two independent sources, command
  `/judge check`).
- feat(kernel): when a message or an answer touches numbers or status facts, the supervisor asks the
  person whether to pass them through `/judge check`; the question does not block. Option
  `assistant.judge` (`ask` by default, `always`, `off`) in `config/company.yaml`; the hook
  `tools/hooks/supervisor.sh` reminds it in Italian and in English.
- feat(core): `tools/core/RENAMES-AGENTS` is the old name → new name map for agents
  (`chief-of-staff` → `cos`, `cfo` → `finance`, `product-manager` → `product`, `ceo-routine` → `ceo`).
  The pull reads it from the source and moves the non-core files left under the old name into
  `os/agents/<new>/` (never overwritten or deleted; a collision is reported), reports without editing
  them the local references to the old names (`--report` included) and is idempotent; `--dry-run` lists
  the moves without writing. `tools/core/agents-index.py` generates `os/agents/AGENTS.md` and
  `AGENTS.en.md` from the `AGENT.md` files; the indexes stay out of the MANIFEST and in instances also
  list local agents.
- feat(audit): `scripts/audit/agent-check.py` is blocking: every agent has the base line, with
  `context-search` first, existing skills only and the same list in IT and EN; no reference to the old
  agent names. The agents index is also checked in CI (`agents-index.py --check`).
- change(agents): every `AGENT.md` carries `**Skill di base:** context-search, …` under the title (EN
  `**Base skills:** …`). Boundaries are written between `compliance` (certifications, policies,
  evidence, `contract-review`) and `legal`, and between `controller` (Org-OS goals) and `judge` (exit
  gate for numbers). The zone file for the CEO's reminders and promises is `ceo-commitments.md`
  (formerly `ceo-routine.md`). Onboarding and system-admin become neither agents nor skills: the useful
  parts are `admin` commands.
- change(protocols): the handoff map and the cross-cutting rules move from `os/agents/AGENTS.md` to
  `os/protocols/agent-handoffs.md`, with the rows for `hr`, `legal` and `judge`; `agent-creator`
  regenerates the index with the script and its template carries the base line.
- fix(audit): `convention-check.py` skips `.astrocode/phases/`, where phase documents deliberately cite
  out-of-roster slugs as counterexamples (already in the code, noted here); the commit slug roster
  includes `hr`, `legal` and `judge`.
- Migration for instances: 1) the nightly pull already uses the downloaded `sync.py`; a manual pull must
  use the new `sync.py`, otherwise local files stay under the old names; 2) the pull moves the local
  commands under `chief-of-staff`, `cfo`, `product-manager` and `ceo-routine` into the `cos`,
  `finance`, `product` and `ceo` folders, and reports collisions (for example a local `AGENT.md`) and
  references to the old names to fix by hand (`CLAUDE.md`, `os/local/`, `default_agent` in
  `config/people.yaml`); 3) rename `ceo-routine.md` to `ceo-commitments.md` in the `direzione` zone;
  4) regenerate `os/agents/AGENTS.md` with `python3 tools/core/agents-index.py` (the nightly pull does
  it by itself) and update your copy of `core-sync.yml` (agents index); 5) local agents, such as
  `moderator`, go in `os/local/agents/` (or stay where they are: the index lists them as local);
  6) add `assistant.judge` in `config/company.yaml` if you want `always` or `off`; without the key it
  is `ask`.
- fix(agents): the `compliance` and `legal` boundary is no longer circular: `compliance` owns contracts (commercial, partner, employment, vendor) via `contract-review`, `legal` owns privacy, intellectual property, terms of service and legal risk. `/ceo pending` no longer lists proposed decisions: they are in `operating-rhythm` `approvals`.
- fix(agents): `legal` no longer hands `hr` outcomes on contracts (those belong to `compliance`) but opinions on people matters; privacy is split: `compliance` keeps DPAs, vendor assessment and GDPR evidence for certifications, `legal` legal bases and privacy audit. Kernel rule 2: 🔴 data lives only in `vault/` (signed contracts in `vault/contratti/{slug}/`), `40-Finance/` and `70-Contratti-Riservati/`; `20-Clienti/{slug}/contratti/` holds only a README pointer. Personal data is not 🔴: it follows the normal privacy rules (never PII in the wiki, learnings, commit messages or briefings), `legal` included.
- fix(agents): signed 🔴 contracts no longer live in the client's contracts folder but only in `vault/`, `40-Finance/` and `70-Contratti-Riservati/`; people onboarding and offboarding (security training, access revocation) stay with `hr` only; GDPR in `gap-analysis` is only a certification framework, the privacy audit is `/legal privacy-audit`; added the `hr`↔`legal` and `sales`→`legal` handoffs. fix(audit): `secret-scan` allows 🔴 files only under `vault/`.
- fix(core): the agents index no longer cuts the mission at abbreviations (`es.`, `e.g.`, `i.e.`, `ecc.`, `etc.`); `/admin rollback` lists in PREPARE the system files added after the tag and removes them with `git rm` (with approval) in the same commit, never `reset --hard`.

## [0.13.0] — feat: one version per skill, bilingual frontmatter and English names

- feat(skills): `os/skills/` has a single version of each of the 32 skills. The 22 skills shared by
  the two templates are in the chosen version (or merged, with the additions in `references/`); 8
  generic skills come in, each with its `.en.md` twin: `analysis-frameworks`, `saas-business-strategy`,
  `communication-principles`, `content-library`, `metrics-tracking`, `naming-strategist`,
  `notebooklm-research`, `publish-to-drive`. Every skill has the frontmatter `name` (equal to the
  folder), a `description` with the full text in Italian and in English within 1024 characters, and an
  `ambito` from a closed list of eight values. Every skill has a descriptive English name.
- feat(core): `tools/core/RENAMES` is the old name → new name map. The pull reads it from the source,
  moves the non-core files left in the old folder to `os/skills/<new>/` (never overwritten or
  deleted), reports without editing them the local references to old names (`--report` included), and
  is idempotent; `--dry-run` lists the moves without writing. `tools/core/skills-index.py` generates
  `os/skills/SKILLS.md` and `SKILLS.en.md` from the frontmatter; the indexes stay out of the MANIFEST
  and in instances also list the local skills.
- feat(hooks): `tools/hooks/link-skills.py` links every skill of `os/skills/` and `os/local/skills/`
  into `.claude/skills/` so Claude Code loads them (relative links, copy where links cannot be
  created, never entries it does not own). `link-hook.py` also registers a `SessionStart` hook that
  runs it; `/admin setup` has the matching step.
- feat(audit): `scripts/audit/skill-check.py` blocks on frontmatter, scope, description length and
  languages, cited or orphan internal files, old names and the map; the skills index is checked in CI
  (`skills-index.py --check`).
- change(kernel): the base skill in the kernel, the hook and the example config is called
  `context-search` (formerly `ricerca-contesto`).
- Migration for instances: 1) the nightly pull already uses the downloaded `sync.py`; a manual pull
  must use the new `sync.py`, otherwise local files stay in the old folders; the map moves the
  folders and the pull lists the local files that cite old names: fix them by hand; 2) re-run
  `python3 tools/hooks/link-hook.py` (`SessionStart` hook) and `python3 tools/hooks/link-skills.py`;
  3) add `.claude/skills/` to the instance `.gitignore`; 4) update your copy of `core-sync.yml`
  (skill check and index); 5) regenerate the index with `python3 tools/core/skills-index.py`; the
  nightly pull regenerates it by itself; 6) systems outside the repo that call the base skill by the
  old name must be updated to the new one.
- fix(audit): `skill-check.py` checks the language of each description part by counting unambiguous function words (at least 3 and more than the other language), no longer any single word.
- fix(skills): `business-writing/references/stop-slop.md` is rewritten in Italian (it was in English).

## [0.12.0] — feat: six portfolio rules in the kernel

- feat(kernel): `os/kernel/core.md` (and `core.en.md`) gets the new "Assistant behaviour" section:
  supervisor on every message (`assistant.supervisor`, default `ceo`) with no exceptions, the
  exception "pure questions get a direct answer" no longer exists; at least one active skill
  (`ricerca-contesto` as the base); context search before answering; `normal` or `compact` voice
  (`assistant.voice`); models per task (`assistant.models`); role declaration
  `: mondo-ruolo <slug>` with `assistant.role_marker`; astro-code when installed; transparency line
  `Model · Agents · Skills · Context · RAG · Style` plus `assistant.transparency.extra_fields`.
  Rules 1–11 keep their numbering.
- feat(hooks): `tools/hooks/supervisor.sh` reminds supervisor, skill and closing line on every
  message by reading `config/company.yaml`; without a config it uses the defaults, always exits 0,
  never blocks and uses no network. `tools/hooks/link-hook.py` registers it as `UserPromptSubmit`
  in `.claude/settings.json` without duplicating it or touching anything else.
- feat(skills): new base skill `ricerca-contesto` (repo RAG, then `assistant.context_sources`
  read-only, citing the files found, declaring the search in the closing line).
- feat(config): `config/company.example.yaml` documents the `assistant:` section.
- feat(admin): `/admin setup` links the hook (new Phase 4b) and checks it in Phase 5.
- feat(core): `tools/hooks/` is a core root: the pull distributes the hook and the helper,
  `--check` verifies them and the hook's exec bit is restored.
- Migration for instances: 1) update `tools/core/sync.py` first (an old `sync.py` rejects entries
  under `tools/hooks/`; the nightly workflow already uses the downloaded one); 2) pull the core;
  3) run `python3 tools/hooks/link-hook.py`; 4) add the `assistant:` section to
  `config/company.yaml` (for example `voice: compact` for those who want the compact voice);
  5) remove from the instance `CLAUDE.md` the rules now in the kernel and the pure-question exception.
- fix(hooks): `supervisor.sh` reads `config/company.yaml` with PyYAML when installed (user site too) and otherwise with a fallback parser that understands comments, quoted values and `>-`/`|` blocks.

## [0.11.0] — feat: core distribution from company-os

- feat(core): company-os is the single master of the core: agents, skills, protocols, common kernel
  rules and the RAG module. One `tools/core/MANIFEST` (`sha256  path` lines and `# version`) with a
  single version, the one in this changelog. `tools/core/sync.py` pulls the core with `--from` (folder
  or `.tar.gz` URL), verifies with `--check` (exit 1 when a core file is modified or missing, and on
  the master when the MANIFEST version is not the latest in this changelog) and regenerates the
  MANIFEST with `--update-manifest`, allowed on the master only. The `--to` option is removed: syncing
  to a folder no longer exists. Protocol in `os/protocols/sync.en.md`.
- feat(rag): the RAG module lives in `tools/rag/` (with the `rag-index.py`, `rag-embed.py`,
  `rag-search.py`, `rag-refresh.py` wrappers) and is part of the core; company-os is its master, with
  no `VERSION` or `sync` of its own. The pattern profile stays per instance in
  `config/rag-profile.json`; the `system/rag/` index is git-ignored.
- change(kernel): the common kernel rules live in `os/kernel/core.md` (and `core.en.md`). Instance
  variants go in `os/local/`, which the sync never reads or writes. `.gitignore`: `local/` becomes
  `/local/`.
- change(admin): `/admin export-template` no longer exports the core (agents, skills, protocols,
  common kernel, RAG): a new instance receives it through the sync. `/admin setup` points to the
  first core pull.
- feat(ci): `.github/workflows/core-sync.yml` runs every night and on demand, pulls the core, opens
  or updates the "core vX.Y.Z" PR from the `core-sync` branch, calls `audit.yml` and merges only if
  it is green. `audit.yml` is callable and has the blocking step `python3 tools/core/sync.py --check`.
- Migration for existing instances:
  1. Move instance-own variants currently inside `os/agents/`, `os/skills/`, `os/protocols/` to
     `os/local/`.
  2. Copy `.github/workflows/core-sync.yml` and the `--check` step of `audit.yml` from the template:
     workflows do not arrive with the sync.
  3. In the repo settings enable "Allow GitHub Actions to create and approve pull requests".
  4. `.gitignore`: replace `local/` with `/local/` and add `system/rag/`.
  5. First run: `python3 <clone>/tools/core/sync.py --root . --from <clone>`, then
     `python3 tools/core/sync.py --check`.
  6. After the first sync PR, remove the old RAG paths by hand: `scripts/rag/`, `scripts/rag-*.py`,
     `tools/rag/rag-*.py` of a different layout, and the module's `MANIFEST` and `VERSION`. The sync
     does not delete what it does not know.
  7. The instance that is RAG master today sets `"master": false` in `config/rag-profile.json`: the
     master is company-os and the workflow stops if it finds `"master": true`.
- fix(core): `.gitattributes` marks binaries as `binary` (the sync no longer normalizes them, so the sha matches the MANIFEST); the export never carries core files, even when the instance has no MANIFEST yet; instance names removed from the alignment lines.

## [0.10.0] — feat: planning with astro-code and the shared-core roadmap

- feat(system): the repo adopts [astro-code](https://github.com/uublive/astro-code) to plan work on
  the template. State lives in `.astrocode/` (project, conventions, decisions, roadmap); milestone,
  phase and decision numbers are claimed from the registry on the `astro-registry` branch.
- feat(system): milestone "Core comune del template (DEC-040)" with four phases still to discuss
  and plan: core distribution (the RAG module mechanism extended to agents, skills, protocols and
  kernel rules, with company-os as master), six portfolio rules in the kernel, a single version of
  the skills, merging the two agent families.
- change(kernel): `CLAUDE.md` and `CLAUDE.en.md` gain an astro-code section; new `AGENTS.md`;
  `.gitignore` excludes `.claude/worktrees/`.

## [0.9.1] — change: default embedding model bge-m3

- change(admin): `/admin setup` Phase 0b (local/hybrid) suggests `ollama pull bge-m3` instead of
  `nomic-embed-text`, which stays as the lightweight alternative for English-only work. Reason:
  `nomic-embed-text` is English-only and gives poorly relevant results on Italian notes; `bge-m3` is
  multilingual and faster to build the index (~1.2 GB vs ~274 MB, 1024-dimension vectors).
- change(config): `config/company.example.yaml → llm.embedding_model`, comment updated.

## [0.9.0] — feat: initial interview — local, cloud or hybrid LLM

- feat(admin): `/admin setup` Phase 0b — right after the language, before generating other files, it
  asks *"Do you want to use a local LLM (e.g. Ollama) for restricted content and search?"*. **Local**:
  machine and RAM, Ollama, models path (an external disk is fine), embedding model; 🔴 only locally.
  **Cloud**: no Ollama questions, keyword search, 🔴 files excluded from search and prompts (said
  plainly). **Hybrid** (recommended if the machine can handle it): cloud for normal work, local only
  for 🔴 and embeddings. Phases 1, 3 and 6 read the choice.
- feat(config): `config/company.example.yaml → llm` (`mode`, `search`, `restricted`, Ollama fields).
  `search: semantic` records the choice: semantic search is coming soon, keyword search is used
  today. `.env.example → OLLAMA_MODELS`.
- docs: `CLAUDE.md` §11, `bootstrap/README.md` (IT/EN).

## [0.8.0] — feat: Operating Rhythm skill, transcripts from a URL, accurate publish dry-run

- feat(skills): `os/skills/operating-rhythm/` — a person's view of the repo, in nine commands:
  `my-day`, `meeting-prep`, `publish-call`, `follow-up-all`, `approvals`, `project-pulse`,
  `new-project`, `record-decision`, `team-radar`. Sources are the zone files (people, accounts,
  opportunities, `P-NNN` projects, `type: minuta` minutes, decisions, `*-pending/` files) plus
  ClickUp, Calendar and Gmail. `publish-call` writes the minutes and updates the opportunity and
  account; external writes stay PREPARE → APPROVE → EXECUTE. Complements the `/cos` commands.
- feat(skills): every meeting command **always** searches the transcripts, with a relevance filter
  (sources shared with other companies), an already-imported check, and nothing from excluded
  meetings in the repo.
- feat(config): `config/integrations.example.yaml → meeting_transcripts` — transcript sources are
  configurable URLs (`sources[]`: `url`, `provider` clickup | drive | url inferred from the host,
  `label`, `title_format`, `shared`) plus `include_terms`/`exclude_terms`.
- fix(osctl): `osctl publish --dry-run` queries Drive read-only and reports only what a real run
  would upload (it used to list the whole `company/` seed); without a key it falls back to "to
  check". New `--only PATH` (alias `--path`, repeatable) to publish chosen files or folders only.
  Tests in `scripts/audit/tests/test_publish.py`.
- docs(protocols): `language.md` §2 — the `.en.md` variant rule applies to system files only.
- Alignment: upstream instance kernel 2.11.0 ↔ company-os 0.8.0.

## [0.7.0] — feat: PDF report template (A4 landscape)

- feat(presentations): `os/skills/presentations/report/` — HTML template for reports and documents
  for clients and partners (PoC, QBR, assessment): a cover and 14 sample pages, one per component
  (action titles, cards, exhibits, tables with status pills, timeline, KPIs, next steps), plus
  `render.sh`, which builds the PDF with headless Chrome and the PNG previews.
- The brand is kept out of the markup: colours in `assets/brand.css` (neutral sample values), logos in
  `assets/logo-ink.png` / `logo-white.png` ("YOUR LOGO" placeholders). The README's "Brand" section
  explains how to adapt it.
- `os/skills/SKILLS.md` index and the presentations skill updated.
- Alignment: upstream instance kernel 2.10.2 ↔ company-os 0.7.0.

## [0.6.0] — feat: Org-OS, mechanical export, aligned with kernel 2.10.0

First version derived with `osctl export-template` instead of by hand: the template picks up
everything generic the source instance built from August to today.

- feat(org-os): agents working as a team on goals. New agents `coo` (orchestrator: plan in waves of
  work orders, dispatch, standup, unblock, checkpoint; reports to the CEO) and `controller`
  (plan-blind verifier: falsifiable criteria before the plan, verification against sources). Role
  charters in `os/org/roles/`, service catalog `os/org/services.yaml`, decision rights
  `os/org/decision-rights.yaml`, protocols `os/protocols/collaboration.md` (ledger, work orders,
  states, escalation, anti-loop) and `os/protocols/autonomy.md` (levels L0–L3: AI goes at most to
  `verified`, closing needs a human signature). The ledger lives in the `direzione` zone (`ops/`).
  `/ceo start` runs the COO standup on active goals.
- feat(audit): `scripts/audit/ledger-check.py` — the Org-OS ledger carries no figures, IBANs, VAT/tax
  IDs or 🔴 content, and has a valid format, resolvable WOs, 🔴 routing only to people with ACL,
  human signatures and an anti-loop budget. Blocking in pre-commit (`--staged`) and CI, with 97
  selftests and a fake ledger in `scripts/audit/fixtures/ledger/`.
- feat(osctl): `osctl export-template` — derives a public template from an instance
  (`config/export.example.yaml`). A merge, not an overwrite: `.en.md` files stay, lines marked
  `@instance` are removed, leak-scan on company, people, emails and clients taken from config, list
  of translations to do. Dry-run by default, never commits or pushes. Selftest in CI.
- feat(osctl): retry with backoff on transient Drive errors; `publish` includes `os/skills` and skips
  `node_modules`.
- feat(kernel): frontmatter rule (`status`, `area`, `waiting_on`) in `CLAUDE.md`, and `Home.md`, an
  Obsidian Bases dashboard that builds its views from it.
- feat(config): `company.example.yaml → positioning.segments`: the segments that sales and
  opportunities refer to now have a key to declare them in (the files used to point to a key the
  example did not have). `integrations.example.yaml → banca.external_accounts` for accounts the bank
  API does not cover.
- fix(skills): the Qonto skill documents the API's real limits (Open Banking accounts excluded,
  User-Agent rejected by Cloudflare with error 1010).
- fix(audit): `system-health.py` also checks the ledger and the pre-commit hook; grace period on
  learning counters after a migration.
- change(i18n): selftest fixtures in `i18n-parity-allow.txt` (test data, not documentation).
- fix(privacy): removed the source instance's vertical from the 0.4.0 changelog.
- Alignment: upstream instance kernel 2.10.0 ↔ company-os 0.6.0.

## [0.5.0] — feat: MIT license, setup interview, reusable example scripts

The template promised an initial interview in five documents and implemented it in none: whoever
cloned it was asked their language and then left alone. That was the worst defect for a system that
lives on its first run.

- feat(legal): added an **MIT** `LICENSE`. Without one the default is all rights reserved: nobody
  could legally reuse the template the README invites them to reuse.
- feat(agents): `os/agents/admin/commands/setup.md` (+ `.en.md`) — the initial interview, written for
  people who are **not technical**. Six phases with binding conduct rules: one question at a time,
  "I don't know" always offered as a valid answer, no jargon without an immediate translation,
  progressive writing (an interrupted setup resumes rather than restarts), never a secret dictated
  in chat. Phase 3 scans the stack by category (bank, invoicing/ERP, payments, CRM, tasks, email,
  documents, compliance) and for each one **proposes what the template already ships** instead of
  leaving the field open. Phase 4, the only genuinely technical one, offers a way out: step-by-step
  guidance, or instructions to hand to whoever runs IT.
- feat(scripts): new `scripts/integrations/` directory with the first two **working** examples,
  `bank-qonto.sh` and `bank_qonto_sync.py` (balances and transactions, **read-only**, no
  dependencies). These are not skeletons: it is code in use in a real deployment, sanitized. The
  header is written for non-programmers. The Keychain account name is configurable and it works off
  macOS via environment variables. Bank coordinates are no longer read or printed.
- fix(skills): `os/skills/qonto/` carried **three false claims**: it pointed at non-existent scripts,
  declared a `pip install requests` dependency that is not needed, and documented a `reconcile`
  subcommand the script never implemented. All three fixed, plus the 6 command files.
- fix(agents): `os/agents/AGENTS.md` did not list `onboard-person`, which exists and is documented in
  its own agent: anyone reading the index believed the command did not exist.
- fix(audit): `scripts/audit/system-health.py` counted the format example inside the fenced code
  block as a learning, so a pristine clone showed an undeserved 🔴 — the first thing a cloner saw
  was a red light. It now strips fenced blocks and withholds judgement below 3 entries (a percentage
  over 1 sample is noise).
- fix(audit): removed three dead entries from `link-lint-allow.txt`, including the two Qonto paths
  that now exist elsewhere: they were masking a genuinely broken reference.

## [0.4.0] — feat: pre-publication sanitization + agent-slug validation

A pre-publication audit showed the export's sanitization was **lexical, not semantic**: it removed
the proper nouns it had a list for, and stopped there. What remained was not a secret, but it was
enough to reconstruct the source company.

- fix(privacy): removed a real email address from `os/protocols/external-writes.md` (+ `.en.md`). It was a
  **working email address of a real person** at a telco customer, with their name and a reference
  to a deal artifact. Third-party personal data, in a public repo.
- fix(privacy): the 6 example tickets used the source instance's real ClickUp prefix → `TASK-…`.
  A short but searchable fingerprint of that workspace.
- fix(privacy): the source instance's vertical (market segments and the regulation used as demand
  driver) was hardcoded across 22 file pairs. It is now parameterized on `config/company.yaml`,
  following the pattern `os/agents/AGENTS.md` already used. NIS2 survives as *an example* of a
  regulatory driver, not as the reader's driver.
- fix(privacy): removed the first-person industry claims ("we sell cybersecurity", "we are B2B2B",
  "SMB scan data"). A generic template cannot tell the reader what market they are in. The
  operational guidance is preserved, rewritten as conditionals pointing at
  `zones/_root/context/COMPANY.md`.
- fix(convention): 24 examples used two agent slugs inherited from the source instance →
  `[finance]` and `[product]`. Neither agent **exists in this roster**: they belonged to the source instance, and they taught adopters
  to break the commit convention of the repo they are writing in.
- feat(audit): `scripts/audit/convention-check.py` — the guardrail that would have caught the line
  above. It derives the roster from `os/agents/*/` (no hand-maintained list) and validates every
  `[slug]` in commit examples. **Blocking in CI.**
- fix(privacy): removed references to `DEC-005` and to an internal audit dated 2026-07-03, both
  events of the source company cited in paths that do not exist here.

## [0.3.0] — feat: IT/EN parity becomes a mechanical guardrail

The bilingual layer existed with nothing verifying that it held. A translation could be missing,
orphaned, or describing behaviour that no longer exists, and nothing said so. In a public
template that is the worst kind of defect, because it breaks nothing: the English-speaking user
simply reads the wrong instructions.

- feat(audit): `scripts/audit/i18n-parity.py` — checks three defects: **MISSING** (Italian base
  file with no variant), **ORPHAN** (variant with no base file), **STALE** (base modified after
  its translation). Freshness is measured on the last commit timestamp, not on mtime, which says
  nothing after a clone. It also reads uncommitted files, so it tells the truth about the working
  tree. Allowlist in `scripts/audit/i18n-parity-allow.txt` for files already in English
  (`README.md`, the writing skill references) and folder READMEs.
- feat(ci): `.github/workflows/audit.yml` — the check is **blocking**, alongside secret-scan and
  link-lint. It needs `fetch-depth: 0`, already present.
- feat(i18n): added `CLAUDE.en.md`. The kernel, the single most important file in the repo, was
  the only Italian system file without an English variant: with `language: en` an adopter
  silently received the kernel in Italian. Pairs are now 142 and the check is green.
- fix(agents): `os/agents/admin/commands/export-template.md` — the export claimed a "mechanical"
  derivation from the private instance, but a blind copy of `os/` **would delete the `.en.md`
  layer**, which lives only here and not in the source instance. Step 2 now states the export is
  a **merge**: base files are overwritten, variants are never deleted, and a variant whose base
  changed must be retranslated **before** the push. Step 4 verifies it with
  `i18n-parity.py --strict`.
- fix(cleanup): removed `os/skills/gmail/commands/test.md`, which contained only the word "test".
- fix(privacy): `CLAUDE.md` used a real customer of the source instance as the example in the
  commit format → replaced with `{customer}`.
- Ritual guardrails updated (close + session-rituals, IT and EN) to include the check.

## [0.2.1] — fix: the cadence-log write moves from `start` to `close`

- fix(agents): `os/agents/ceo/commands/close.md` — new step 3 **Cadence log**, as mandatory as the
  session wiki. Previously the update to `direzione/ceo-cadence.md` was specified **only** in step 7 of
  `/ceo start`, i.e. in the middle of the briefing: if the session moved on to something else, the
  write was silently skipped and the cadence log became a false source of truth for every later
  session that read it. Steps 3-9 renumbered to 4-10.
- fix(agents): `os/agents/ceo/commands/start.md` — new step 2 **Cadence freshness check**, the mirror
  image of the stale session detector: if the most recent wiki page is more than 5 days ahead of the
  cadence log, the log is stale and realignment is offered. Step 1 catches the session without a wiki,
  step 2 the wiki without a cadence entry. Steps 2-8 renumbered to 3-9; step 8 (former 7) now states it
  is no longer the only write point.
- fix(protocols): `os/protocols/session-rituals.md` — the same two insertions in the admin ritual
  (START and CLOSE), plus a common rule: a mandatory write does not live inside a long interaction.
- `.en.md` variants updated in parallel for all three files.
- **Zone note**: `direzione` is `drive_master`, so the cadence log is written **on Drive**, never on the
  `company/direzione/` snapshot (kernel rule §5). The new steps say so explicitly.
- Requires `osctl publish` to distribute to Drive.

## [0.2.0] — feat: bilingual IT/EN + language protocol

- feat(protocols): `os/protocols/language.md` — language chosen in the initial interview
  (`config/company.yaml → language`); governs replies, md generation and which variant of
  the system files is presented/published; switchable at any time in chat
- feat(i18n): English `.en.md` variant next to every system file (agents, skills,
  protocols, workflows, zones, context, bootstrap, ARCHITECTURE, system) — 142 files
- feat(osctl): `Config.language` + variant selection in publish (with `en` system files
  go to Drive in English); fallback to `*.example.yaml` on a fresh clone
- feat(docs): `README.md` in English (primary) + `README.it.md`
- fix: `system/system/wiki` path typo in opportunity-management

## [0.1.0] — initial template — feat: CompanyOS

AI company operating system, reusable public template.

- Two-plane architecture: git repo = master of the system (agents, protocols, guardrails,
  config); Google Drive = operational master with native per-zone ACLs.
- 10 agents (ceo, cos, sales, delivery, product, cto, finance, compliance, marketing, admin),
  curated skills, protocols, workflows.
- `osctl`: bootstrap / publish / snapshot / acl-audit (git ↔ Drive).
- Standalone markdown viewer; mechanical guardrails (secret-scan, link-lint, frontmatter, health)
  in CI and pre-commit.
- Progressive collaborator onboarding (one zone at a time, via interview).
