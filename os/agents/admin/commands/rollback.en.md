# /admin rollback — Restore system files to a tag

## Purpose
Return **only the system files** to the state of a tag. It implements the "Rollback" section of
`os/protocols/changelog.md`: there are the list of system paths and what is never restored; this
command does not repeat it and does not add to it.

## Input
- `list`, or a tag `vX.Y.Z`. Optional: the reason for the rollback.

## Steps
1. **`list`**: list the version tags with date and message
   (`git for-each-ref --sort=-creatordate --format='%(refname:short) | %(creatordate:short) | %(subject)' refs/tags`,
   `v*` only) and stop.
2. **Check** that the tag exists and the repo is clean; otherwise stop and say so.
3. **PREPARE**: show the diff between HEAD and the tag **limited to the protocol's system paths**
   (`git diff --stat <tag> HEAD -- <system paths>`): files that go back, files added after the tag
   that would be removed, files removed after the tag that would come back. List the files added after
   the tag (`git diff --name-status --diff-filter=A <tag> HEAD -- <system paths>`): the checkout does
   not delete them, so EXECUTE removes them only with approval. State that `company/`,
   `vault/`, `system/wiki/`, the real config (gitignored) and the historical changelog stay as they are.
4. **APPROVE**: ask the founder for explicit confirmation, with the tag in the confirmation text. No
   other answer counts.
5. **EXECUTE**: `git checkout <tag> -- <system paths>`, then `git rm` the files added after the tag that
   PREPARE listed and the founder approved (the checkout does not remove them), then **a new commit**
   (`[admin] system: rollback to vX.Y.Z`). Never `git reset --hard`, never `--force`, never rewrite
   history: the previous point stays reachable from the earlier commit.
6. **Changelog**: in the same commit, a `change` entry at the top of `system/CHANGELOG.md` and
   `system/CHANGELOG.en.md` ("rollback to vX.Y.Z", reason, SHA of the tag). Historical entries are not
   touched.
7. **After**: propose `/admin publish` to distribute the return to Drive. In instances, warn that core
   files return to the master's version at the next pull (`os/protocols/sync.md`): to keep the
   rollback, stop pulling or return to a master with that version.

## Output format (in chat)
```
Rollback — {date}
From: {current version} → to: {vX.Y.Z} · Files restored: {n} · removed: {n} · brought back: {n}
Unchanged: data and real config · Commit: {short SHA}
```

## What it does not do
- It does not touch operational data, real config, wiki and changelog history.
- It does not delete or move tags, does not publish to Drive, does not push unless the founder asks.
- It is not `/admin checkpoint` (which creates the return points) nor `/admin changelog` (which
  records forward changes).

## Destination
A new commit on the current branch (system files + a `change` entry in both changelogs). No other file.

## Handoff
Distribution → `/admin publish` · operational impact of the return → `ceo`.
