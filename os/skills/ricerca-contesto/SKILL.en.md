---
name: ricerca-contesto
description: Searches the company context (the repo RAG, then read-only external sources) before answering, cites the files found and declares the search on the closing line.
ambito: Base skill, used by every agent on every interaction; never writes to external sources.
status: attivo
area: sistema
---

# Context search

Core base skill. Use it before answering any question that depends on what the company knows or
has decided: do not answer from memory, search first. The supervisor (`assistant.supervisor`)
loads it on every message.

## Steps, in order

1. **Search the repo RAG.** From the repo root:

   ```bash
   python3 tools/rag/rag-search.py "<question>"
   ```

   The wrapper refreshes the incremental index by itself before searching. Add `--semantic` only
   if a semantic index exists (see `tools/rag/README.md`). 🔴 content stays out of search and
   prompt according to `llm.restricted` in `config/company.yaml`.
2. **Search the external sources**, only if `assistant.context_sources` in `config/company.yaml`
   is present and not empty: query each listed source **read-only**. If the key is missing or
   empty, skip this step without reporting an error. Never write to these sources.
3. **Cite the files found.** In the answer, name the paths each fact comes from
   (`path/file.md`). A fact without a source is declared as such.
4. **Declare the search on the closing line.** The `RAG` field of the transparency line is `yes`
   only if the step 1 search was really run in this message, otherwise `no`. If you find nothing,
   write "not found": do not invent.

## Limits

- Read-only: the skill changes no file, except the index (`system/rag/`, outside git).
- No network beyond what the sources in `assistant.context_sources` need.
