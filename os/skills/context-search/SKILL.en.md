---
name: context-search
description: "IT: Cerca nel contesto dell'azienda prima di rispondere: prima nel RAG del repo, poi nelle fonti esterne configurate, sempre in sola lettura. Serve a ogni domanda che dipende da ciò che l'azienda sa o ha deciso, senza rispondere a memoria. Cita i file trovati e dichiara la ricerca sulla riga finale. È la skill di base di ogni agente. EN: Searches the company context before answering: first the repo RAG, then the configured external sources, always read-only. Use it for every question that depends on what the company knows or has decided, instead of answering from memory. It cites the files it found and declares the search on the closing line. It is the base skill of every agent."
ambito: sistema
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

   **If the question is about a fact of the person you work with** (a link, a name, a number, a
   date, where a file is, who someone is, what was decided) and the RAG does not find it, step 1 is
   not done: grep all the nearby portfolio repos (the folders next to this repo), including the parts
   that copies and snapshots do not carry (marketing, sales, delivery). Then step 2. A command that
   fails, or comes back empty because of an error, does not count as "not there": read the output and
   run it again, fixed.
2. **Search the external sources**, only if `assistant.context_sources` in `config/company.yaml`
   is present and not empty: query each listed source **read-only**. If the key is missing or
   empty, skip this step without reporting an error. Never write to these sources.
3. **Cite the files found.** In the answer, name the paths each fact comes from
   (`path/file.md`). A fact without a source is declared as such.
   Before asking the person for a fact of their own, steps 1 and 2 must all be done: what the
   system knows is not asked. If you ask in the end, the question says where you searched and why
   it is not enough. This holds mid-task too: a missing fact in a slide, an email or a document is
   searched for, not left as a placeholder.
4. **Declare the search on the closing line.** The `RAG` field of the transparency line is `yes`
   only if the step 1 search was really run in this message, otherwise `no`. If you find nothing,
   write "not found": do not invent.

## Limits

- Read-only: the skill changes no file, except the index (`system/rag/`, outside git).
- No network beyond what the sources in `assistant.context_sources` need.
