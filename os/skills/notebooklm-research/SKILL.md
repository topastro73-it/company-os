---
name: notebooklm-research
description: "IT: Dà agli agenti accesso a basi documentali su Google NotebookLM tramite MCP, per interrogare specifiche, norme, documentazione tecnica, documenti per la due diligence e report di mercato con risposte ancorate alle fonti e citazioni. Definisce il flusso scegli, chiedi, usa, i profili di configurazione, le regole di sicurezza e il comportamento quando il server non risponde. Usala per ricerca documentale e per preparare riunioni. EN: Gives agents access to document knowledge bases on Google NotebookLM through MCP, to query specifications, regulations, technical documentation, due diligence documents and market reports with source-grounded answers and citations. It defines the select, ask, use flow, the configuration profiles, the safety rules and the behaviour when the server does not respond. Use it for document research and meeting preparation."
ambito: strumenti
---

# Skill: NotebookLM Research

## Scopo

Dare agli agenti accesso a basi documentali su Google NotebookLM tramite MCP. NotebookLM permette di caricare documenti (PDF, siti web, YouTube, Google Docs) e interrogarli con risposte ancorate alle fonti e con citazioni.

Casi d'uso principali:
- **Ricerca documentale**: interrogare specifiche, norme e documentazione tecnica caricate su NotebookLM
- **Due diligence**: analisi di documenti per gli investitori, contratti, report di mercato
- **Sintesi tra documenti**: risposte che combinano informazioni da più fonti caricate
- **Preparazione di riunioni**: briefing basati sui documenti pertinenti

## Chi la usa e per cosa

| Agente | Uso principale | Notebook tipici |
|--------|---------------|-----------------|
| **CEO** | Due diligence per gli investitori, ricerca di mercato, preparazione del consiglio | Ricerca di mercato, documenti per gli investitori, materiali del consiglio |
| **Product** | Specifiche tecniche, documentazione dei concorrenti, standard di settore | Documentazione di prodotto, analisi dei concorrenti, standard |
| **CTO** | Documentazione tecnica, architettura, RFC | Documenti tecnici, specifiche di architettura, standard di sicurezza |
| **Chief of Staff** | Report tra funzioni, policy aziendali, materiali strategici | Policy aziendali, documenti strategici, note di riunione |
| **Sales** | Documentazione dei potenziali clienti, case study, materiali per gare | Ricerca sui potenziali clienti, case study, materiali per gare |
| **Compliance** | Norme, modelli di contratto, quadri di conformità | Normative (per esempio NIS2, GDPR), modelli di contratto, documenti di conformità |

## Strumenti MCP

### Lettura (sola lettura, nessuna approvazione)

| Strumento | Uso |
|-----------|-----|
| `ask_question` | Interroga il notebook selezionato, con risposte ancorate alle fonti e citazioni |
| `get_health` | Verifica lo stato del server MCP |
| `list_notebooks` | Elenca i notebook salvati nella libreria locale |
| `select_notebook` | Seleziona il notebook attivo per le domande |
| `get_notebook` | Dettagli del notebook corrente |
| `search_notebooks` | Cerca i notebook per tag o parola chiave |
| `get_library_stats` | Statistiche d'uso della libreria (solo profilo full) |

### Scrittura (con approvazione)

| Strumento | Uso |
|-----------|-----|
| `setup_auth` | Autenticazione Google via browser, da fare una volta sola |
| `list_sessions` | Mostra le sessioni di autenticazione attive |
| `add_notebook` | Salva un link NotebookLM nella libreria locale con tag e descrizione |
| `update_notebook` | Modifica i metadati di un notebook (tag, descrizione) |
| `remove_notebook` | Toglie un notebook dalla libreria (solo profilo full) |

Le scritture toccano la libreria locale e l'account Google: si chiede l'approvazione umana prima di ognuna, secondo `os/protocols/external-writes.md`.

## Flusso: SELECT → ASK → USE

### 1. SELECT: scegli il notebook

```
list_notebooks          → vedi tutti i notebook disponibili
search_notebooks        → cerca per tag o parola chiave
select_notebook         → attiva il notebook per le domande
```

### 2. ASK: interroga

```
ask_question            → fai la domanda al notebook attivo
                          Le risposte includono citazioni dai documenti sorgente
```

### 3. USE: usa il risultato

- Sintetizza la risposta nel contesto dell'agente
- **Mai copiare risposte integrali**: usa riassunti e spunti chiave
- Cita la fonte: «Da NotebookLM [nome del notebook]: ...»

## Profili di configurazione

| Profilo | Strumenti disponibili | Uso consigliato |
|---------|----------------------|-----------------|
| `minimal` | 5 strumenti (solo domande) | Consultazione rapida in sola lettura |
| `standard` | 10 strumenti (domande + libreria) | Uso quotidiano, **profilo consigliato** |
| `full` | 16 strumenti (tutto, anche amministrazione) | Primo setup e manutenzione |

Configurazione:
```bash
npx notebooklm-mcp config set profile standard
```

## Setup iniziale

1. **Autenticazione**: esegui `setup_auth`, si apre il browser per l'accesso Google
2. **Crea i notebook** su notebooklm.google.com e carica i documenti
3. **Aggiungi alla libreria**: `add_notebook` con link, tag e descrizione
4. **Prova**: `select_notebook` → `ask_question`

**Raccomandazione**: usa un account Google dedicato all'automazione.

## Regole di sicurezza (OBBLIGATORIE)

1. **Mai salvare risposte integrali nel repo**: solo riassunti e spunti chiave
2. **Mai dati sensibili in file versionati**: importi, dati personali e contenuti coperti da NDA restano nel notebook; i dati 🔴 non si caricano su NotebookLM senza una decisione esplicita del CEO
3. **Citare la fonte**: quando usi informazioni da NotebookLM, indica il notebook d'origine
4. **Account dedicato**: usa un account Google separato da quello personale o aziendale principale
5. **Niente credenziali su NotebookLM**: i notebook possono essere condivisi, non caricare file con token o password

## Dove vivono i dati

| Dato | Posizione |
|------|-----------|
| Notebook e documenti | notebooklm.google.com (cloud di Google) |
| Libreria locale (metadati) | Cartella di configurazione del server MCP, sul computer di chi lo usa |
| Configurazione MCP | File di configurazione del client MCP (non versionato) |
| Output usati dagli agenti | Sintetizzati nei documenti della zona pertinente (mai grezzi) |

## Integrazione con il ritmo operativo

Il ritmo è descritto nella skill `operating-rhythm`.

- **Giornaliero**: non richiesta di default
- **Settimanale**: consultazione dei notebook di mercato e concorrenti per la revisione settimanale
- **Mensile**: due diligence sui documenti per gli investitori prima del consiglio; revisione di norme e conformità (per esempio NIS2, GDPR) se ci sono aggiornamenti

## Degrado graduale se l'MCP non risponde

Se il server NotebookLM MCP non è disponibile (autenticazione scaduta, browser assente, rete):
- **Segnala** al CEO quale funzione manca
- **Prosegui** con i dati disponibili nelle zone
- **Non bloccare** il lavoro: i notebook sono contesto aggiuntivo, non fonte primaria
