<!-- astro-discuss: captured -->
# Fase 4 — Agenti: unione delle due famiglie

## Obiettivo

Il template contiene l'unione degli agenti delle due famiglie di template e ogni istanza li riceve
tutti con il core. Dove il ruolo è lo stesso i nomi convergono su quelli di company-os; entrano gli
agenti generici che mancano; ogni `AGENT.md` dichiara le sue skill di base, con `context-search`
sempre presente, usando i nomi della fase 3.

## Stato di partenza (verificato il 2026-12-04, confronto in sola lettura)

- company-os: 12 agenti (admin, ceo, compliance, controller, coo, cos, cto, delivery, finance,
  marketing, product, sales), con `.en.md`.
- L'altro template: 12 agenti più una cartella `_shared/`. Stesso nome: ceo, cto, marketing, sales.
  Stesso ruolo con altro nome: chief-of-staff (= cos), cfo (= finance), product-manager (= product),
  ceo-routine (coach operativo giornaliero del CEO, confluisce in ceo). Solo lì: hr, legal,
  onboarding. Nessun `.en.md`.
- Un agente "giudice" (un numero o un fatto di stato esce solo se verificato su due fonti) esiste
  solo in un'istanza; un agente "moderator" solo nelle istanze nate dall'altro template.
- admin ha già `setup` e `onboard-person`, che coprono gran parte di onboarding; controller è il
  verificatore dell'Org-OS (il giudice lo affianca sui numeri, non lo sostituisce).
- Nessun `AGENT.md` ha la riga "Skill di base".

## Decisioni (Andrea, 2026-12-04, "tutte come consigli")

1. **Unione per confronto, approvata:** per ogni coppia con lo stesso ruolo (ceo, cto, marketing,
   sales, cos, finance, product) un agente confronta le due versioni e propone: tenere company-os
   oppure fondere, aggiungendo dall'altra solo comandi e regole generiche che mancano. Il piano
   contiene la tabella da approvare prima dell'esecuzione.
2. **ceo-routine dentro ceo:** i suoi comandi si confrontano con la skill `operating-rhythm`; ciò
   che manca diventa un comando di ceo, il resto si scarta perché già coperto.
3. **Nomi brevi in inglese:** `hr` e `legal` restano; il giudice entra come `judge`. Il roster degli
   slug dei commit (convention-check) si aggiorna.
4. **system-admin** non diventa una skill: le parti utili diventano comandi dell'agente admin, se
   admin non le ha già.
5. **Riga "Skill di base":** in ogni `AGENT.md` e `AGENT.en.md`, sotto il titolo,
   `**Skill di base:** context-search, <skill dell'agente>` (EN: `**Base skills:** …`) con i nomi
   della fase 3; controllo bloccante in CI: ogni skill citata esiste e `context-search` c'è sempre.
6. **Mappa dei rinomini degli agenti per le istanze**, sullo stile di `tools/core/RENAMES`:
   chief-of-staff → cos, cfo → finance, product-manager → product, ceo-routine → ceo. Il pull sposta
   le cartelle e segnala i riferimenti locali senza modificarli.
7. **Indice `AGENTS.md` generato** dagli `AGENT.md` e controllato in CI; fuori dal MANIFEST (nelle
   istanze può elencare agenti locali).
8. **Nuovi agenti completi:** hr, legal e judge ricevono `.en.md` e vengono ripuliti da dati
   d'istanza; moderator resta fuori.
9. **La cartella `_shared/` dell'altro template** (azienda, glossario, principi) corrisponde a
   `zones/_root/context/`: fuori da questa fase, si sistema nella migrazione delle istanze.

10. **Judge su richiesta a ogni numero (correzione di Andrea):** oltre a `/judge check`, il kernel
    chiede alla persona di usare il judge ogni volta che si parla di numeri o fatti di stato; il
    gancio del supervisore lo ricorda. La domanda non blocca. Configurabile in
    `assistant.judge: ask | always | off`, default `ask`.

## Scope

Dentro: unione degli agenti con lo stesso ruolo (tabella approvata); hr, legal, judge nuovi IT/EN;
comandi utili di ceo-routine in ceo; parti utili di system-admin e onboarding in admin; riga
"Skill di base" in ogni agente con controllo CI; mappa dei rinomini agenti applicata dal pull;
indice AGENTS.md generato; roster dei commit; changelog (MINOR) e MANIFEST.

Fuori: moderator; `_shared/` e contesto d'istanza; migrazione delle istanze; contenuto delle skill.

## Vincoli

- Repo pubblico: confronto con l'altro template e con le istanze in sola lettura; nei file del
  template niente nomi d'istanza o d'azienda, clienti, persone reali o percorsi personali.
- Bilinguismo IT/EN, guardrail CI verdi, `sync.py --check` verde, MANIFEST e versione coerenti.

## Domande aperte

- Nessuna. Le scelte 6–9 erano le raccomandazioni anticipate del secondo giro, confermate insieme
  al primo.
