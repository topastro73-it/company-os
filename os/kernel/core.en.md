---
status: attivo
area: kernel
---

# Common kernel rules (core)

Rules common to every CompanyOS instance. This file belongs to the core: company-os distributes it and instances import it from `CLAUDE.md`.

## First line of every reply

`🟣 **[Claude]**` — always, no exceptions.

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
   cap table, IBAN, tax/VAT numbers, non-public financials, salaries — only `vault/` (in git; signed contracts in `vault/contratti/{slug}/`),
   `40-Finance/` and `70-Contratti-Riservati/` on Drive; `20-Clienti/{slug}/contratti/` holds only a README pointer), 🟡 INTERNAL (default), 🟢 PUBLIC. Never put PII or 🔴 data in the wiki,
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

## Assistant behaviour

Behaviour rules common to every instance. The variable parts live in
`config/company.yaml → assistant:`; without a config the defaults written here apply. The hook
`tools/hooks/supervisor.sh` reminds these rules on every message, but it only reminds: it never
blocks.

### Supervisor on every message

Every message, even a one-line question, is taken by the supervisor: the agent named by
`assistant.supervisor` (default `ceo`). Simple question: the supervisor answers in its role,
without subagents. Two or more competences needed: it launches the subagents and coordinates. The
exception "pure questions get a direct answer" no longer exists: no message skips the supervisor.

### An active skill on every interaction

At least one skill is active on every interaction. The base skill is `context-search`
(`os/skills/context-search/SKILL.en.md`); add the one the task needs.

### Context search before answering

Before answering anything that depends on what the company knows or has decided, search: first the
repo RAG, then the sources in `assistant.context_sources`, read-only (step skipped if the key is
missing or empty). Cite the files found; if nothing turns up, write "not found". The steps are in
the `context-search` skill.

### Numbers and status facts

When a message from the person or the answer contains numbers or status facts (revenue, payments
received, costs, balances, deadlines; signed, paid, open, closed, metrics), before taking them as
good the assistant asks the person, in one line, whether to run them through `/judge check` (the
`judge` agent: verification on two independent sources). The question is asked once per answer and
does not block the answer. `assistant.judge` is `ask` (default, even without config: it asks),
`always` (goes through the judge without asking) or `off` (does not ask).

### Voice

`assistant.voice` is `normal` (default) or `compact`. With `compact`, chat replies work like
this: answer first, no ceremony, short sentences, every technical fact intact. It applies to chat
only: files, commits, notes, emails and messages to third parties stay in normal, full prose. Go
back to full prose for safety warnings, irreversible actions, drafts awaiting approval, and
questions or options put to the person, and whenever the agent is confused. The language stays
the instance's language.

### Models per task

Whoever launches a subagent picks the model explicitly from the key that matches the task:
`assistant.models.lookup` (searches, reads, data gathering, mechanical checks),
`assistant.models.routine` (routine work: drafts, triage, simple edits), `assistant.models.critical`
(decisions, complex code, verification, 🔴 data). When in doubt, go one level up. The main
session's model is chosen by the person: if the task does not suit it, the agent says so in one
line and proposes the change, without making it. No external router.

### Role declaration

With `assistant.role_marker: true`, whoever takes on a role runs `: mondo-ruolo <slug>` as the
first command (it is harmless: it signals the role to any session monitor). With the default
value, `false`, it does not.

### astro-code

If astro-code is installed, structured work on the system goes through it, with the block of
instructions that `ac init` writes in `CLAUDE.md`. If it is not installed, nothing is imposed.

### Transparency line

The last line of every reply, distinct from the first, has these fixed fields in this order:
`Model · Agents · Skills · Context · RAG · Style`. `Skills` is always there (at least
`context-search` or the skill used); `Agents` is never `none` (at least the supervisor); an
unused field is `no`; values must be true. Optional fields are appended at the end only if listed
in `assistant.transparency.extra_fields`; without a config there are none. Example:

```
Model: <model> · Agents: ceo · Skills: context-search · Context: no · RAG: yes · Style: normal
```

## Commit format

`[agent] action: description` — e.g. `[sales] opportunity: {customer} expansion → negotiation`,
`[admin] system: new delivery/qbr command`, `[snapshot] drive: 2026-07-04`.

## Frontmatter of .md files

Every new `.md` file starts with this frontmatter: `status` (`da-smistare` | `attivo` |
`in-attesa` | `fatto` | `archiviato`), `area` and, if `status: in-attesa`, also
`waiting_on` (who or what is awaited). The views in `Home.md` (Obsidian Bases) run on
these fields. The status values are identifiers: keep them as written.

## Core and local variants

This file belongs to the core: it is locked and distributed by company-os through the sync; do not edit it in the instance (a later sync restores the master's version).
Instance variants go in `os/local/` and apply **in addition**, in the order core → `os/local/` → the instance `CLAUDE.md` (the last one to speak wins).
