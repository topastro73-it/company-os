---
name: publish-to-drive
description: "IT: Guida la condivisione verso terzi (commercialista, partner, consulenti, auditor) di un output tramite Google Drive, rispettando il modello a zone: Drive è il master delle zone operative, le zone git verso Drive si pubblicano con osctl publish. Ogni scrittura esterna segue preparazione, approvazione ed esecuzione, con un cancello di privacy che nel dubbio non pubblica. Usala quando un output deve uscire verso una persona esterna. EN: Guides sharing an output with third parties (accountant, partners, advisors, auditors) through Google Drive, following the zone model: Drive is the master of the operational zones, git-to-Drive zones are published with osctl publish. Every external write follows prepare, approve and execute, with a privacy gate that does not publish when in doubt. Use it when an output has to reach an external person."
ambito: strumenti
---

# Skill: Publish to Drive

## Purpose

Share an output with a **third party** (accountant, partner, advisor, auditor: external people who do not use git) in a controlled, **one-way** manner. It is an external write: it always follows `os/protocols/external-writes.md` (PREPARE → APPROVE → EXECUTE) and goes through the privacy gate below.

This skill is **not** for letting the author see their own output: that arrives straight away in chat and in the working zone. Publish only when the recipient is someone else.

## How the zones work

Access is decided by the zone's Drive ACL (`config/acl.yaml`, protocol `os/protocols/zones-and-permissions.md`), not by this skill. Each zone has a sync direction:

| Zone type | Master | How to publish |
|---|---|---|
| `drive_master` (direzione, commerciale, clienti, prodotto, finance, compliance, marketing…) | **Drive**. `company/<zone>/` holds the snapshot (`osctl snapshot`) | The copy for a third party goes in the **zone subfolder built for them** (for example `per-commercialista/`, `evidence/`), where the ACL adds only that reader. Do not create a copy outside the zone and never widen access |
| `git_to_drive` (`_os`, `shared`) | **git** | `osctl publish`: the repo is the source, Drive is the read-only copy |

Rules that follow:
- **One direction only**: from master to copy, never the reverse. Fixes a third party makes on the copy are carried back to the master by hand.
- **Never bypass the ACL «for convenience»**: do not duplicate content in a zone wider than the one it came from.
- **The master is not touched**: you publish a copy, you do not move or edit the original.

## Privacy gate (MANDATORY, fail-closed)

Before publishing **any** file, read the tier in the frontmatter (`tier:`):

| Tier | Publishable? | How |
|------|--------------|-----|
| 🟢 PUBLIC | yes | directly |
| 🟡 INTERNAL | only **redacted** | pseudonymise customer names (initials and role), remove personal data and sensitive numbers, then publish the redacted copy |
| 🔴 RESTRICTED | **never** | blocked: signed contracts, cap tables, IBANs, tax codes and VAT numbers, non-public financial statements, compensation never leave |

**Fail-closed**: publishing to a third party cannot be taken back, so the gate does not let anything through when in doubt. If a file **has no explicit tier**, **do not publish it**: ask the CEO to classify it (or classify it yourself and get confirmation) before going on. Do not apply the 🟡 default used for internal work: an unclassified file may be 🔴. An uncertain tier, a source zone you do not recognise or a destination the ACL does not provide for also mean **do not publish and ask**.

Personal-data rules are in the `os/protocols/zones-and-permissions.md` protocol (PII section). Redacted copies are kept in an unversioned local work area (`local/`) and are **never committed**.

## Commands

- `publish <path>`: publishes a specific file or folder (after the privacy gate)
- `publish --session`: proposes the 🟢/🟡 files new or changed in the session, for approval
- `publish --status`: shows what has already been published and when, from the files in `publish-done/`

## Flow: GATE → PREPARE → APPROVE → EXECUTE

### 1. GATE: filter by tier
- Drop the 🔴 files. Mark the 🟡 ones for redaction. Keep the 🟢 ones.
- Files with no explicit tier go in a «to classify» list and do not proceed.
- For 🟡 files, produce the redacted copy in the unversioned local area.

### 2. PREPARE: write the approval file
Create `company/{zone}/publish-pending/YYYY-MM-DD-publish.md` with `system: drive-publish` and `status: pending`, in the protocol's format. Each row states: source file, tier, whether redacted, recipient, destination Drive folder. The file must be enough to judge the action without opening Drive. Files «to classify» and dropped ones appear in a separate list, with the reason.

### 3. APPROVE: wait for the human ok
Execute only after explicit approval on the specific file. A generic «ok» on something else does not count. If the file is more than 7 days old, reconfirm the data. Partial approval applies to the remaining rows.

### 4. EXECUTE: upload (one-way)
- `git_to_drive` zones: `osctl publish --dry-run --only <path>` to see what it would upload, then `osctl publish --only <path>` after approval.
- `drive_master` zones: upload the copy to the third party's subfolder with the Drive connector. If the connector is unavailable, the file stays ready in `publish-pending/` and you report it: no untracked manual upload.
- Mark the outcome of each row in the file (`→ done` with the Drive file name, or the error), then `status: executed` and move it to `publish-done/`. That log feeds `publish --status`.
- Never read back into the repo the changes a third party made on the copy.

## Configuration

- Credentials and Drive folder identifiers live in `.env` and `config/acl.yaml` (not versioned), never in a skill's text or in a commit.
- The destination folders for third parties are the ones declared in the subzones of `config/acl.yaml`.

## Safety rules (MANDATORY)

1. **Never 🔴 on Drive to a third party**: the gate is not optional.
2. **🟡 only redacted**: pseudonymise before publishing.
3. **When in doubt, do not publish**: missing tier, uncertain zone or unplanned destination = stop and ask.
4. **One-way**: from master to copy, never the reverse.
5. **Never without approval** on the approval file.
6. **Redacted copies stay local**, never committed.
7. **Public template**: no real token, no real folder identifier, no third-party name.
