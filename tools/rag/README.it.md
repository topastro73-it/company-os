---
status: attivo
area: sistema
---

# RAG locale: trovare le note per parola e per significato

Due livelli, entrambi **solo su questa macchina**: l'indice vive in `system/rag/`, che è in
`.gitignore` e non entra mai nel repo.

| Livello | Comando | Quando gira | Dipendenze |
|---|---|---|---|
| Parole chiave (tag, testo, grafo) | `python3 tools/rag/rag-index.py` | a ogni commit (pre-commit, incrementale, < 1 s) e prima di ogni ricerca | nessuna |
| Semantico (embedding) | `python3 tools/rag/rag-embed.py` | a fine sessione o a mano: è lento | Ollama |

## Un modulo comune a più repo

company-os è il master di questo modulo (ADR-004, ADR-008). Ogni repo derivato riceve una copia
identica e bloccata di `tools/rag/`.

- **Master**: il repo il cui `config/rag-profile.json` ha `"master": true`. Qui è company-os. Le
  modifiche si fanno solo lì.
- **Copia bloccata**: negli altri repo `tools/rag/` è una copia identica, elencata con lo sha256 in
  `tools/core/MANIFEST` insieme al resto del core. `python3 tools/core/sync.py --check` fallisce se
  un file è stato modificato a mano o aggiunto.
- **Cosa resta del repo**: `config/rag-profile.json`, fuori dal modulo, con i prefissi e i
  pattern 🔴 del repo e il file di config che contiene `rag.include_restricted`.

## Indicizzare

```bash
python3 tools/rag/rag-index.py            # incrementale; --full rilegge tutto
python3 tools/rag/rag-embed.py --dry-run  # quali file ricalcolerebbe (nessuna chiamata a Ollama)
python3 tools/rag/rag-embed.py            # embedding dei soli file cambiati (hash del contenuto)
python3 tools/rag/rag-embed.py --rebuild  # tutto da capo, es. dopo un cambio di modello (alias: --full)
python3 tools/rag/rag-embed.py --check    # host e modello raggiungibili? (exit 2 se no)
python3 tools/rag/rag-refresh.py          # fine sessione: indice + embedding, esce sempre 0
```

I `.md` sono divisi in pezzi per titolo e paragrafo (~500–700 token, le sezioni piccole unite,
con una coda ripetuta tra pezzi consecutivi). I vettori stanno in `system/rag/vectors.sqlite`.
Gli store di versioni precedenti (`embeddings.sqlite`, `kw-cache.json`) vengono cancellati.

## Cercare

```bash
python3 tools/rag/rag-search.py "pricing partner"               # parole chiave
python3 tools/rag/rag-search.py --semantic "accordo rivenditore" # ibrida: parole chiave + significato
python3 tools/rag/rag-search.py --context "billing partner"      # ricerca combinata a parole chiave
python3 tools/rag/rag-search.py --tag nis2 | --related <file.md> | --limit 5 | --json
```

`--semantic` fonde i due ranking con Reciprocal Rank Fusion (k = 60). Se Ollama non risponde,
o l'indice semantico non c'è ancora, la ricerca usa le sole parole chiave e lo scrive su
stderr; non fallisce.

## Variabili d'ambiente e config

| Variabile | Default | A cosa serve |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | server Ollama; è l'**unico** indirizzo di rete che il RAG contatta. Se non è impostato vale `ollama_host:` in `local/rag.yaml` (config di questa macchina, gitignored), poi `rag.ollama_host` nel file di config del repo |
| `RAG_EMBED_MODEL` | `bge-m3` | modello di embedding, multilingue (italiano + inglese, 1024 dimensioni). Se lo cambi, `rag-embed.py` ricalcola tutto da solo |
| `OLLAMA_MODELS` | (di Ollama) | si imposta sul **server** Ollama, sulla macchina che ospita il sistema: cartella dei modelli |
| `RAG_EMBEDDER` | `ollama` | `fake` = embedder finto deterministico, per prove senza Ollama |
| `RAG_INCLUDE_RESTRICTED` | — | `1`/`true`/`0`/`false`; vale **solo** se il profilo ha `"env_include_restricted": true` |
| `RAG_HOOK` | `1` | `0` = il pre-commit non aggiorna l'indice (dove l'hook lo prevede) |

Avvio del server sulla macchina host (una volta):

```bash
OLLAMA_MODELS=/Volumes/<ssd>/ollama-models ollama serve
```

```bash
ollama pull bge-m3
```

Per puntare a un Ollama su un'altra macchina senza toccare l'ambiente, crea `local/rag.yaml`:

```yaml
ollama_host: http://localhost:11434
```

## Embedding automatici a fine sessione

Il close lancia `python3 tools/rag/rag-embed.py --best-effort --quiet` (oppure `rag-refresh.py`,
che aggiorna prima anche l'indice a parole chiave): ricalcola solo i file cambiati. Ogni problema
(Ollama giù, modello assente, errore a metà) diventa un avviso su stderr e l'uscita è sempre 0.

## Privacy

- 🔴 in ogni repo, non si possono togliere: cartelle `vault/` e `private/` a ogni profondità,
  `local/` solo alla radice (un `local/` più in basso, come `os/local/`, si indicizza), file con
  `-signed-`, `iban-`, `cf-`, `cap-table` nel nome, frontmatter con `RESTRICTED` o 🔴 (chiavi
  `tier`, `privacy`, `privacy_tier`, `privacy-tier`, maiuscole e liste comprese, BOM compreso).
- 🔴 del singolo repo: `restricted_prefixes` e `restricted_patterns` in `config/rag-profile.json`.
  Prefissi e pattern valgono senza distinzione di maiuscole.
- Esclusi anche i percorsi 🔴 citati nel frontmatter (`related:`, anche come `../vault/…`) o nei
  wikilink, e i link simbolici che puntano a file 🔴 o fuori dal repo. In cache finiscono solo le
  chiavi di frontmatter che servono alla ricerca.
- `rag.include_restricted: true` (scritto esattamente `true`) nel file `config_file` del profilo li
  include nella ricerca locale. Ogni `rag-search.py` aggiorna prima l'indice a parole chiave
  (incrementale, ~0,2 s): un file appena marcato 🔴, o il ritorno a `false`, non esce mai da un
  indice vecchio (riepilogo `summary.md` compreso). Tornando a `false`, `rag-embed.py` toglie i
  vettori 🔴 e compatta il database (`VACUUM`, `secure_delete`); fino ad allora la parte semantica
  della ricerca li scarta comunque.
- Le chiamate a Ollama ignorano `http_proxy`/`https_proxy` e il proxy di sistema: il testo delle
  note va solo a `OLLAMA_HOST`.
- `local/` resta fuori sempre.

## Test

```bash
python3 -m unittest tools/rag/tests/test_rag.py
```

La suite è la stessa in ogni repo (embedder finto, profilo del repo). Il file di test del repo la
importa e aggiunge i controlli di cablaggio (gitignore, hook, close). Il test con Ollama vero parte
solo se `OLLAMA_HOST` è impostato e risponde.
