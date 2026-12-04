<!-- astro-discuss: captured -->
# Fase 2 — Sei regole di portfolio nel kernel

## Obiettivo

Il kernel comune (`os/kernel/core.md`, distribuito dalla fase 1) porta le sei regole di
comportamento che le istanze oggi scrivono a mano: supervisore a ogni messaggio senza eccezioni,
almeno una skill sempre attiva con `ricerca-contesto`, dichiarazione di ruolo per un monitor delle
sessioni, voce compatta, ricerca nel contesto (RAG) prima di rispondere, astro-code per il lavoro
strutturato, riga di trasparenza con il campo `Skills`. Le parti che cambiano da azienda ad azienda
sono opzioni di configurazione, non testo nel kernel.

## Stato di partenza (verificato il 2026-12-04)

- `os/kernel/core.md` non ha nessuna delle sei regole; il template non ha `.claude/` né ganci.
- Le istanze le hanno in `CLAUDE.md`, scritte a mano e diverse tra loro: gancio
  `UserPromptSubmit` che stampa un promemoria, riga finale
  `Model · Agents · Context · RAG · Vault · Learnings · Style`, voce compatta come skill esterna,
  `: mondo-ruolo <slug>` come primo comando, regola "le domande pure hanno risposta diretta"
  (eccezione che questa fase toglie). La skill `ricerca-contesto` esiste solo in un'istanza.
- Il modulo RAG (`tools/rag/`, wrapper `rag-search.py`) è già nel core.

## Decisioni (Andrea, 2026-12-04, "tutte come consigli")

1. **Le regole stanno nel kernel distribuito** (`os/kernel/core.md` + `core.en.md`). Le parti
   variabili si leggono da `config/company.yaml` → nuova sezione `assistant:`, documentata in
   `config/company.example.yaml`. Il kernel è uguale per tutti.
2. **Gancio a ogni messaggio nel core**: `tools/hooks/supervisor.sh` (generico, legge
   `assistant.supervisor` dalla config, stampa il promemoria su supervisore, skill e riga finale;
   ricorda, non obbliga). `/admin setup` lo collega in `.claude/settings.json`
   (`UserPromptSubmit`), che resta dell'istanza e fuori dal MANIFEST. `tools/hooks/` diventa una
   radice del core.
3. **Skill `ricerca-contesto` nel core**: `os/skills/ricerca-contesto/SKILL.md` + `.en.md`, con
   frontmatter `name`, `description`, `ambito`. Passi: ricerca nel RAG del repo (`tools/rag`), poi
   nelle fonti esterne elencate in `assistant.context_sources` (sola lettura), citazione dei file,
   dichiarazione nella riga finale. Il nome resta `ricerca-contesto` in tutte le lingue.
4. **Supervisore senza eccezioni**: ogni messaggio lo prende il supervisore dell'istanza
   (`assistant.supervisor`, default `ceo`), anche una domanda di una riga. Domanda semplice:
   risponde lui nel suo ruolo, senza subagenti. Due o più competenze: lancia i subagenti e coordina.
   Il kernel dice in modo esplicito che l'eccezione "le domande pure hanno risposta diretta" non
   esiste più.
5. **Riga di trasparenza**: campi fissi `Model · Agents · Skills · Context · RAG · Style`; `Skills`
   obbligatorio, `Agents` mai `none` (almeno il supervisore). Campi opzionali (es. `Vault`,
   `Learnings`) accesi da `assistant.transparency.extra_fields`. Valori veri: un campo non usato
   è `no`.
6. **Voce e modello per compito come opzioni generiche**: `assistant.voice: normal | compact`
   (default `normal` nel template; le istanze che la vogliono la accendono da config, passo della migrazione); la voce compatta è descritta nel kernel (risposta prima, frasi brevi, fatti
   tecnici intatti, solo chat, prosa piena per avvisi, azioni irreversibili, bozze e domande), senza
   dipendere da una skill esterna. `assistant.models: {lookup, routine, critical}` mappa i compiti
   sui modelli dei subagenti; la sessione principale la sceglie la persona, l'agente propone il
   cambio senza farlo da solo; nessun router esterno.
7. **Dichiarazione di ruolo opzionale**: `assistant.role_marker: false` di default; se acceso, chi
   assume un ruolo esegue `: mondo-ruolo <slug>` come primo comando (`:` è il builtin della shell che
   non fa niente), così un monitor delle sessioni riconosce il ruolo. Il nome del comando resta
   `mondo-ruolo` perché il monitor già in uso riconosce le sessioni da quel nome (correzione di
   Andrea, riportata dall'assistente del progetto). Nel kernel è descritto in modo generico.
8. **astro-code condizionale**: "il lavoro strutturato sul sistema passa da astro-code quando è
   installato". Il blocco scritto da `ac init` resta in `CLAUDE.md`, fuori dal kernel.
9. **Confine con la fase 4**: qui solo kernel, gancio, skill `ricerca-contesto`, opzioni di config e
   documentazione. La riga "Skill di base" in ogni `AGENT.md` resta alla fase 4.

## Scope

Dentro: kernel IT/EN; `tools/hooks/supervisor.sh` + aggiunta di `tools/hooks/` alle radici del core
(sync, export-template, MANIFEST); skill `ricerca-contesto` IT/EN; sezione `assistant:` in
`config/company.example.yaml`; passo di collegamento del gancio in `/admin setup` IT/EN; test del
gancio e delle nuove radici; changelog (MINOR) e MANIFEST alla nuova versione.

Fuori: riga "Skill di base" negli `AGENT.md` (fase 4); unificazione delle skill (fase 3); contatori
di un monitor delle sessioni; agenti esterni (es. un assistente su un'altra macchina); migrazione
delle istanze.

## Vincoli

- Repo pubblico: niente nomi d'istanza, di strumenti privati o di persone; nessun percorso
  personale. Voce compatta e modelli descritti come opzioni generiche.
- Un'istanza senza sezione `assistant:` deve funzionare con i default (supervisore `ceo`, voce
  `normal`, role marker spento, nessuna fonte esterna).
- Il gancio non deve mai bloccare un messaggio né richiedere rete; se la config manca usa i default.
- Bilinguismo IT/EN nello stesso commit; guardrail CI verdi; `sync.py --check` verde.

## Domande aperte

- Nessuna. Le scelte 5–9 erano le raccomandazioni anticipate del secondo giro, confermate da Andrea
  insieme al primo ("tutte come consigli").
