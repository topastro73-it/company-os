# Sync — file lifecycle between git and Drive

Two planes, two masters: the **system** lives in git, the **operational** lives on Drive.
`osctl` (in `tools/osctl/`) moves files in the direction declared by `sync:` in `config/acl.yaml`.

## 1. A single master per file

Every file has **one master only**. Never two-way on the same file.

| Direction | Zones | Master | The other side is |
|---|---|---|---|
| `git_to_drive` (publish) | `_os`, `shared` | git | read-only copy on Drive |
| `drive_master` (snapshot) | direzione, commerciale, clienti, prodotto, finance, compliance, marketing | Drive | versioned snapshot in `company/` (finance → `vault/`) |

In an admin session you may edit the `company/` snapshot **only** if the file is git-master
or if right afterwards you republish the change to the Drive master; otherwise edit on Drive.

## 2. Publish (git → Drive)

`osctl publish` distributes the system to the Drive zones:
- `zones/` → the zone `CLAUDE.md` files and context (`_OS/`, root, `90-Condivisi/`)
- selected `os/` (agents, protocols, workflows, templates, skills) → `_OS/`
- `tools/viewer/viewer.html` → `_OS/`
- initial `company/` seeds at bootstrap

**When**: mandatory after every merge of a system change (see
`os/protocols/changelog.md`); the collaborator always works on the latest published version.
On Drive these files are **read-only**: nobody edits them there — changes go through git.

## 3. Snapshot (Drive → git)

`osctl snapshot` downloads the Drive-master zones and commits:
- standard zones → `company/{zona}/` (e.g. `10-Commerciale/` → `company/commerciale/`)
- `40-Finance/` → `vault/finance/` (the admin's private repo, never in the main repo)
- commit: `[snapshot] drive: YYYY-MM-DD`

**When**:
- **Nightly** — GitHub Action with service account (backup and full versioning of the operational plane too)
- **At the admin `/close`** — so the session closes with the real state of the zones

Git remains the versioning and the backup of everything, but for the Drive-master zones it is a **copy**, not the master.

## 4. Conflicts — the master wins

If the same file turns out modified on both sides:
1. **The zone's master wins** (Drive for the operational zones, git for `_os`/`shared`)
2. The losing version is not thrown away: save it as `{nome}.conflict-YYYY-MM-DD.md`
   next to the snapshot and flag it to the admin in the sync summary
3. Never an automatic merge between the two sides: whoever wrote on the wrong side re-applies by hand on the master

Prevention: never edit the snapshot of a Drive-master zone unless you can immediately
carry the change back to Drive.

## 5. Google Doc conversion

Deliverables for humans are published **also** as a Google Doc in the same folder,
so anyone with Drive access can open and comment on them without installing anything. The conversion
triggers on publish when:
- the frontmatter has `render: gdoc`, **or**
- the frontmatter `type:` is among the defaults of `config/acl.yaml` →
  `publish.gdoc_default_for: [report, proposta, qbr, investor-update]`

Rules:
- the `.md` remains the **source of truth**; the Google Doc is a regenerable artifact
- substantive edits received as comments on the Doc → carried back to the `.md`, then re-rendered
- the regenerated Doc **overwrites** the previous one (same file, same ID: links don't break)

## 6. If osctl is not available

Missing MCP/network/credentials do not block the work:
1. **Work on the files** you have (`company/` snapshot for the admin, local Drive folder for collaborators)
2. Flag: "osctl unavailable — local changes ready, sync on restore"
3. System changes stay in git and get published at the first usable `osctl publish`
4. On restore: first `snapshot` (align the state), then `publish` (distribute the system)
5. No manual operation on Drive that simulates the sync (risk of a double master)

## 7. Core: master company-os → instances

Besides the two git/Drive planes, the **core** (agents, skills, protocols, kernel, RAG module) has a
single master: **company-os**. Instances never receive pushes: they **pull** it (ADR-004, ADR-008).

**What the core is.** The explicit list of files in tools/core/MANIFEST: one `sha256  path` line per
file plus the `# version X.Y.Z` line. The master generates the MANIFEST from the files tracked under
`tools/core/`, `tools/rag/`, `os/agents/`, `os/skills/`, `os/protocols/` and `os/kernel/` (the common
kernel rules live in `os/kernel/core.md`). The indexes that mix in instance entries stay out
(`os/agents/AGENTS.md`, `os/skills/SKILLS.md`, `os/protocols/README.md` and their `.en.md` twins):
they belong to the instance.

**One version.** The core has a single version, the one in company-os's `system/CHANGELOG.md`.
Instances have no core version of their own: their changelog is theirs.

**Receiving it the first time and after.** From the instance root, with a company-os clone nearby or
a `.tar.gz` archive:

```bash
python3 <clone>/tools/core/sync.py --root . --from <clone>              # local folder
python3 <clone>/tools/core/sync.py --root . --from <.tar.gz URL>        # e.g. a GitHub ref archive
python3 <clone>/tools/core/sync.py --root . --from <clone> --dry-run    # list, write nothing
python3 tools/core/sync.py --check                                      # verify
```

The pull checks every source sha256 before writing, installs files atomically and writes the MANIFEST
last. A second pull with nothing new changes nothing. A version older than yours is refused (needs
`--force`). A file removed from the core is deleted if untouched; if you changed it locally it stays
and a warning appears. `--report FILE` writes the PR text and `--github-output FILE` appends
`changed=` and `version=`. No token is needed. Syncing the other way (from the master to a folder) no
longer exists.

**Where variants go.** In `os/local/` (your own agents, skills or protocols). The sync never reads or
writes it. A file of your own inside a core folder (for example an extra agent in `os/agents/`) is not
touched: `--check` reports it as a warning and does not fail.

**What the sync never touches.** `config/` (including `config/rag-profile.json` with the instance's
patterns), `os/local/`, `CLAUDE.md`, the workflows in `.github/workflows/` and any file outside the
MANIFEST. A source MANIFEST entry pointing there is rejected.

**What makes `--check` fail** (exit 1, with the file name): a core file modified, deleted or with a
hash different from the MANIFEST; a missing MANIFEST or invalid entries; on the master, a `# version`
that differs from the newest entry of `system/CHANGELOG.md`. Exit 2: invalid source or source MANIFEST
during a pull. In an instance the fix is always to run `--from` again: never patch the core by hand.

**Nightly workflow.** `.github/workflows/core-sync.yml` (not part of the core: it comes with the
template or is copied once) runs every night and by hand (`workflow_dispatch`, with an optional ref).
It downloads the source without a token (the instance's `CORE_SOURCE` variable moves it; empty =
public company-os), pulls the core and, if it changed, opens or updates the PR **core vX.Y.Z** from
the `core-sync` branch. It then calls the instance's `audit.yml` on that branch and merges the PR only
if it is green (auto-merge, otherwise direct merge). If CI fails the PR stays open to be looked at.
The workflow stops if `config/rag-profile.json` says `"master": true` in an instance.

**How the core is fixed.** Only in company-os, never in an instance: edit the file, add the
`system/CHANGELOG.md` entry, run `python3 tools/core/sync.py --update-manifest` (only the master
allows it) and commit everything together. Instances receive it the next night.

**Renamed skills.** The core carries `tools/core/RENAMES`, the `<old> <new>` map of skill folder names
(ADR-013). The map is cumulative, with no chains or repeats; an invalid map in the source stops the
pull with exit 2 before anything is written. For every old folder `os/skills/<old>/` still present in
the instance the pull:
- treats the files of the old MANIFEST as usual (removed if intact, warning if modified: they stay);
- **moves** every non-core file (a note or a file added by hand) to `os/skills/<new>/`, same subpath,
  byte for byte; if the destination exists or is a core file it warns about a collision and the file
  stays where it is: it never overwrites or deletes;
- warns if `os/local/skills/<new>/` exists (the local skill shadows the core one).

Then it **reports**, without changing anything, references to the old names in `os/local/`, `zones/`,
`config/` (excluding `*.example.yaml`), `CLAUDE.md`, `CLAUDE.en.md`, `os/skills/SKILLS*.md` and
`os/agents/AGENTS*.md`: one `file:line: old → new` line each, in the output and in `--report`, to fix
by hand. `--dry-run` shows moves and reports without writing. The second pull has nothing left to
move. To use the map, a manual pull must run with the new `sync.py`.

**Renamed agents.** The same mechanism applies to agents: the core carries `tools/core/RENAMES-AGENTS`,
the `<old> <new>` map of folder names in `os/agents/` (ADR-014), with the same rules (cumulative, no
chains or repeats, exit 2 before writing if it is invalid or not in the source MANIFEST). For every old
folder `os/agents/<old>/` still present the pull:
- **moves** every non-core file to `os/agents/<new>/`, same subpath, byte for byte; the new folder may
  already exist (two old agents can merge into one);
- on a **collision** (the destination exists or is a core file) it warns and the file stays where it is:
  it never overwrites or deletes;
- warns if `os/local/agents/<new>/` exists.

It reports, without changing anything, references to the old names in the same files the skill scan
covers: `agents/<old>`, the slug `[<old>]`, the command `/<old>` and, for hyphenated names, the whole
name. The output and `--report` have an "Agenti rinominati" section (moves and collisions) and the
references go in the existing section. `--dry-run` writes nothing; the second pull moves nothing.
