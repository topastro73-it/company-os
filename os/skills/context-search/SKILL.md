---
name: context-search
description: "IT: Cerca nel contesto dell'azienda prima di rispondere: prima nel RAG del repo, poi nelle fonti esterne configurate, sempre in sola lettura. Serve a ogni domanda che dipende da ciò che l'azienda sa o ha deciso, senza rispondere a memoria. Cita i file trovati e dichiara la ricerca sulla riga finale. È la skill di base di ogni agente. EN: Searches the company context before answering: first the repo RAG, then the configured external sources, always read-only. Use it for every question that depends on what the company knows or has decided, instead of answering from memory. It cites the files it found and declares the search on the closing line. It is the base skill of every agent."
ambito: sistema
---

# Ricerca nel contesto

Skill di base del core. Si usa prima di rispondere a una domanda che dipende da ciò che l'azienda
sa o ha deciso: non si risponde a memoria, si cerca prima. Il supervisore (`assistant.supervisor`)
la carica a ogni messaggio.

## Passi, nell'ordine

1. **Cerca nel RAG del repo.** Dalla radice del repo:

   ```bash
   python3 tools/rag/rag-search.py "<domanda>"
   ```

   Il wrapper aggiorna da solo l'indice incrementale prima di cercare. Aggiungi `--semantic` solo
   se esiste un indice semantico (vedi `tools/rag/README.md`). I contenuti 🔴 restano fuori dalla
   ricerca e dal prompt secondo `llm.restricted` in `config/company.yaml`.

   **Se la domanda riguarda un fatto della persona con cui lavori** (un link, un nome, un numero,
   una data, dove sta un file, chi è una persona, cosa si è deciso) e il RAG non lo trova, il passo 1
   non è finito: fai un grep su tutti i repo vicini del portfolio (le cartelle accanto a questo repo),
   comprese le parti che le copie e gli snapshot non portano (marketing, commerciale, delivery). Poi
   il passo 2. Un comando che fallisce o esce vuoto per un errore non vale come "non c'è": leggi
   l'output e rilancialo corretto.
2. **Cerca nelle fonti esterne**, solo se `assistant.context_sources` in `config/company.yaml` è
   presente e non vuota: interroga ogni fonte elencata **in sola lettura**. Se la chiave manca o è
   vuota, salta questo passo senza segnalarlo come errore. Non scrivere mai in queste fonti.
3. **Cita i file trovati.** Nella risposta nomina i percorsi dei file da cui viene ogni fatto
   (`percorso/file.md`). Un fatto senza fonte si dichiara tale.
   Prima di chiedere alla persona un fatto suo, i passi 1 e 2 vanno fatti tutti: quello che il
   sistema sa non si chiede. Se alla fine chiedi, la domanda dice dove hai cercato e perché non
   basta. Vale anche a metà lavoro: un dato mancante in una slide, in una mail o in un documento si
   cerca, non resta come segnaposto.
4. **Dichiara la ricerca nella riga finale.** Il campo `RAG` della riga di trasparenza vale
   `yes` solo se la ricerca del passo 1 è stata fatta davvero in questo messaggio, altrimenti `no`.
   Se non trovi nulla, scrivi "non trovato": non inventare.

## Limiti

- Sola lettura: la skill non modifica file, indice escluso (`system/rag/`, fuori da git).
- Nessuna rete oltre a quella che le fonti di `assistant.context_sources` richiedono.
