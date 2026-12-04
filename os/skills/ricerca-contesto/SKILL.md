---
name: ricerca-contesto
description: Cerca nel contesto dell'azienda (RAG del repo, poi fonti esterne in sola lettura) prima di rispondere, cita i file trovati e dichiara la ricerca nella riga finale.
ambito: Base, usata da ogni agente a ogni interazione; non scrive mai nelle fonti esterne.
status: attivo
area: sistema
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
2. **Cerca nelle fonti esterne**, solo se `assistant.context_sources` in `config/company.yaml` è
   presente e non vuota: interroga ogni fonte elencata **in sola lettura**. Se la chiave manca o è
   vuota, salta questo passo senza segnalarlo come errore. Non scrivere mai in queste fonti.
3. **Cita i file trovati.** Nella risposta nomina i percorsi dei file da cui viene ogni fatto
   (`percorso/file.md`). Un fatto senza fonte si dichiara tale.
4. **Dichiara la ricerca nella riga finale.** Il campo `RAG` della riga di trasparenza vale
   `yes` solo se la ricerca del passo 1 è stata fatta davvero in questo messaggio, altrimenti `no`.
   Se non trovi nulla, scrivi "non trovato": non inventare.

## Limiti

- Sola lettura: la skill non modifica file, indice escluso (`system/rag/`, fuori da git).
- Nessuna rete oltre a quella che le fonti di `assistant.context_sources` richiedono.
