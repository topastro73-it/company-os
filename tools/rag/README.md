---
status: attivo
area: sistema
---

# Local RAG: find notes by word and by meaning

Two layers, both **local to this machine**: the index lives in `system/rag/`, which is in
`.gitignore` and never enters the repo.

| Layer | Command | When it runs | Dependencies |
|---|---|---|---|
| Keywords (tags, text, graph) | `python3 tools/rag/rag-index.py` | on every commit (pre-commit, incremental, < 1 s) and before every search | none |
| Semantic (embeddings) | `python3 tools/rag/rag-embed.py` | at session close or by hand: it is slow | Ollama |

## One module shared by several repos

company-os is the master of this module (ADR-004, ADR-008). Every repo derived from it receives
an identical, locked copy of `tools/rag/`.

- **Master**: the repo whose `config/rag-profile.json` has `"master": true`. Here, that is
  company-os. Changes are made there only.
- **Locked copy**: in the other repos `tools/rag/` is an identical copy, listed with sha256 hashes
  in `tools/core/MANIFEST` together with the rest of the core. `python3 tools/core/sync.py --check`
  fails if a file was edited or added by hand.
- **What belongs to the repo**: `config/rag-profile.json`, outside the module, with the repo's 🔴
  prefixes and patterns and the config file that holds `rag.include_restricted`.

## Indexing

```bash
python3 tools/rag/rag-index.py            # incremental; --full rereads everything
python3 tools/rag/rag-embed.py --dry-run  # which files it would re-embed (no call to Ollama)
python3 tools/rag/rag-embed.py            # embeds changed files only (content hash)
python3 tools/rag/rag-embed.py --rebuild  # from scratch, e.g. after a model change (alias: --full)
python3 tools/rag/rag-embed.py --check    # are host and model reachable? (exit 2 if not)
python3 tools/rag/rag-refresh.py          # session close: index + embeddings, always exits 0
```

`.md` files are split by heading and paragraph (~500–700 tokens, small sections merged, with a
repeated tail between consecutive chunks). Vectors live in `system/rag/vectors.sqlite`. Stores
from earlier versions (`embeddings.sqlite`, `kw-cache.json`) are deleted.

## Searching

```bash
python3 tools/rag/rag-search.py "pricing partner"               # keywords
python3 tools/rag/rag-search.py --semantic "reseller agreement"  # hybrid: keywords + meaning
python3 tools/rag/rag-search.py --context "billing partner"      # combined keyword search
python3 tools/rag/rag-search.py --tag nis2 | --related <file.md> | --limit 5 | --json
```

`--semantic` fuses the two rankings with Reciprocal Rank Fusion (k = 60). If Ollama does not
answer, or there is no semantic index yet, the search uses keywords only and says so on stderr;
it does not fail.

## Environment and config

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server; the **only** network address the RAG contacts. If unset: `ollama_host:` in `local/rag.yaml` (this machine's config, gitignored), then `rag.ollama_host` in the repo's config file |
| `RAG_EMBED_MODEL` | `bge-m3` | embedding model, multilingual (Italian + English, 1024 dims). Change it and `rag-embed.py` rebuilds by itself |
| `OLLAMA_MODELS` | (Ollama's) | set on the Ollama **server**, on the machine hosting the system: model folder |
| `RAG_EMBEDDER` | `ollama` | `fake` = deterministic fake embedder, to try things without Ollama |
| `RAG_INCLUDE_RESTRICTED` | — | `1`/`true`/`0`/`false`; honoured **only** if the profile has `"env_include_restricted": true` |
| `RAG_HOOK` | `1` | `0` = the pre-commit does not refresh the index (where the hook supports it) |

Start the server on the host machine (once):

```bash
OLLAMA_MODELS=/Volumes/<ssd>/ollama-models ollama serve
```

```bash
ollama pull bge-m3
```

To point at an Ollama on another machine without touching the environment, create `local/rag.yaml`:

```yaml
ollama_host: http://localhost:11434
```

## Automatic embeddings at session close

The close runs `python3 tools/rag/rag-embed.py --best-effort --quiet` (or `rag-refresh.py`, which
also refreshes the keyword index first): only changed files are re-embedded. Any problem (Ollama
down, model missing, failure halfway) becomes a warning on stderr and the exit code is always 0.

## Privacy

- 🔴 in every repo, cannot be removed: `vault/` and `private/` folders at any depth, `local/` at the
  repo root only (a deeper `local/`, such as `os/local/`, is indexed), files with
  `-signed-`, `iban-`, `cf-`, `cap-table` in the name, frontmatter with `RESTRICTED` or 🔴 (keys
  `tier`, `privacy`, `privacy_tier`, `privacy-tier`, any case, lists and BOM included).
- 🔴 for one repo: `restricted_prefixes` and `restricted_patterns` in `config/rag-profile.json`.
  Prefixes and patterns are case-insensitive.
- Also excluded: 🔴 paths cited in frontmatter (`related:`, also as `../vault/…`) or in wikilinks,
  and symlinks pointing to 🔴 files or outside the repo. Only the frontmatter keys the search needs
  are cached.
- `rag.include_restricted: true` (written exactly `true`) in the profile's `config_file` includes
  them in local search. Every `rag-search.py` first refreshes the keyword index (incremental,
  ~0.2 s): a file just marked 🔴, or switching back to `false`, never leaks from a stale index
  (`summary.md` included). Back to `false`, `rag-embed.py` removes the 🔴 vectors and compacts the
  database (`VACUUM`, `secure_delete`); until then the semantic side of search drops them anyway.
- Calls to Ollama ignore `http_proxy`/`https_proxy` and the system proxy: note text goes only to
  `OLLAMA_HOST`.
- `local/` is always out.

## Tests

```bash
python3 -m unittest tools/rag/tests/test_rag.py
```

The suite is the same in every repo (fake embedder, the repo's profile). The repo's own test file
imports it and adds the wiring checks (gitignore, hook, close). The real-Ollama test runs only if
`OLLAMA_HOST` is set and answers.
