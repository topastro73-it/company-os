# /admin checkpoint — Restore point with a tag

## Purpose
Create an annotated tag `vX.Y.Z` on the current changelog version, to have a point to return to with
`/admin rollback`. It implements the "Checkpoint" section of `os/protocols/changelog.md`: there you
find when to propose it (MINOR or MAJOR changes) and what a checkpoint is; here only the steps.

## Input
- Optional: a short description of the checkpoint.

## Steps
1. **Clean repo**: `git status --short` must be empty. If not, list the files and stop: commit first
   (with a changelog entry, as the protocol says).
2. **Version**: it is the one at the top of `system/CHANGELOG.md`. If a tag `vX.Y.Z` already exists
   for that version, stop: the checkpoint is already there (tags are not overwritten).
3. **PREPARE**: show what you will do: tag `vX.Y.Z` on the current commit (short SHA), message
   `checkpoint: vX.Y.Z — {date} — {description}`.
4. **APPROVE**: wait for the founder's go-ahead. No confirmation, no tag.
5. **EXECUTE (local)**: `git tag -a vX.Y.Z -m "<message>"`.
6. **Push the tag**: ask for a second, separate confirmation; only then `git push origin vX.Y.Z`.
   Never `--force`, never move or delete a tag already published.
7. Confirm in two lines: version, SHA, and the command to return (`/admin rollback vX.Y.Z`).

## What it does not do
- It does not write to the changelog or commit anything: the tag does not change files.
- It does not publish to Drive: that is `/admin publish`.
- It does not duplicate `/admin changelog`, which records the change and fixes the version.

## Destination
Git tag `vX.Y.Z` (local, then remote only after confirmation). No file.

## Handoff
Distribute the tagged version → `/admin publish` · return to a tag → `/admin rollback`.
