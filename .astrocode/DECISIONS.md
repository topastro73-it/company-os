# Decisions — company-os

> Append-only ADR-lite log. Each entry: what we decided, why, and what we rejected.
> Add entries with `ac decision add "<title>" --why "…" --rejected "…"` or
> `/astro-decision`. Agents read this so past decisions are respected, not relitigated.

## ADR-001 — Un solo master per file: sistema in git verso Drive (osctl publish), operativo da Drive verso git (osctl snapshot)
_2026-12-04 · at ad96dd0_

**Why:** Evita conflitti two-way sullo stesso file; regola 5 del kernel e os/protocols/sync.md

## ADR-002 — Runtime = Claude Code che legge i file; codice solo Python 3 stdlib (piu client Google per Drive) e bash, nessun server
_2026-12-04 · at ad96dd0_

**Why:** Il template deve girare su qualsiasi macchina senza installazioni; il codice serve solo a sincronizzare e controllare

## ADR-003 — Bilinguismo obbligatorio: file base italiano + gemello .en.md, allineamento controllato da i18n-parity in CI
_2026-12-04 · at ad96dd0_

**Why:** Il template serve istanze in italiano e in inglese; la lingua operativa si sceglie in config/company.yaml

## ADR-004 — company-os e' il master del core comune del template (agenti, skill, protocolli, regole del kernel)
_2026-12-04 · at ad96dd0_

**Why:** DEC-040: le istanze derivano e aggiornano il core da qui invece di mantenerne copie divergenti

## ADR-005 — Le regole comuni del kernel vivono in un file a parte, bloccato e distribuito dal master; il CLAUDE.md di ogni istanza lo richiama e tiene solo le parti proprie
_2026-12-04 · at 5497f49_

**Why:** Il CLAUDE.md mescola regole comuni e dati d'istanza: separarle permette di distribuire le prime senza toccare le seconde (fase 1, scelta 2A)

**Rejected:** Blocco tra marcatori dentro CLAUDE.md riscritto dal sync

## ADR-006 — I file del core sono bloccati nelle istanze; le varianti vivono in file locali fuori dal MANIFEST
_2026-12-04 · at 5497f49_

**Why:** Una copia modificata a mano diverge in silenzio; --check la rende visibile e le varianti restano esplicite (fase 1, scelta 3A)

**Rejected:** Override: un file del core modificato nell'istanza viene saltato dal sync

## ADR-007 — Le istanze tirano il core da company-os con un workflow GitHub notturno che apre una PR e la unisce da sola a CI verde; --check gira a ogni push
_2026-12-04 · at 5497f49_

**Why:** L'aggiornamento non deve dipendere dalla memoria di nessuno e il master non deve conoscere le istanze (fase 1, scelta 4 A1)

**Rejected:** Push dal master con sync --to; job launchd sul Mac; gancio a inizio sessione

## ADR-008 — Il core ha un solo percorso in tutte le istanze (quello di company-os) e una sola versione, legata a quella di company-os; export-template non riporta il core nel template e sync --to non esiste
_2026-12-04 · at 9aa4f6f_

**Why:** Un percorso e una versione unici tengono il sync semplice e verificabile; il core scorre in una sola direzione, dal master alle istanze (fase 1, secondo giro)

**Rejected:** Percorso dichiarato per istanza; un MANIFEST per area; push dal master

## ADR-009 — Le regole di comportamento dell'agente (supervisore, skill sempre attiva, riga di trasparenza, voce, modelli, ruolo) stanno nel kernel distribuito; le parti variabili sono opzioni in config/company.yaml sezione assistant
_2026-12-04 · at b12525c_

**Why:** Un solo testo per tutte le istanze, ognuna si regola dalla config senza toccare il core (fase 2)

**Rejected:** Un file per regola in os/protocols

## ADR-010 — Ogni messaggio lo prende il supervisore dell'istanza, senza eccezioni per le domande semplici; un gancio del core (tools/hooks/supervisor.sh) lo ricorda a ogni messaggio
_2026-12-04 · at b12525c_

**Why:** Un agente e almeno una skill a ogni interazione; il gancio rende la regola visibile senza bloccare (fase 2)

**Rejected:** Eccezione per le domande pure; regola senza gancio

## ADR-011 — Ogni skill del core ha frontmatter name (uguale alla cartella), description completa in italiano e inglese, e ambito da una lista chiusa di 8 valori controllata in CI; Claude Code le carica tramite link in .claude/skills creati da un helper del core
_2026-12-04 · at 1b5afb0_

**Why:** Skill caricabili da sole e ordinate per ambito come campo, non come cartelle (fase 3, DEC-040 punti 1 e 9)

**Rejected:** ambito libero; skill spostate in .claude/skills; description in una sola lingua

## ADR-012 — Le skill del template hanno nomi di cartella in inglese, esplicativi; name nel frontmatter coincide; ogni rinomina aggiorna tutti i riferimenti nello stesso commit
_2026-12-04 · at 29dee73_

**Why:** Nomi leggibili e coerenti in un template bilingue (fase 3, scelta di Andrea)

**Rejected:** Tenere i nomi attuali, anche italiani

## ADR-013 — Il core porta una mappa dei rinomini delle skill; il pull la usa per spostare le cartelle rinominate nelle istanze e segnalare i riferimenti locali ai vecchi nomi
_2026-12-04 · at a1753f3_

**Why:** Rinominare tutte le skill senza rompere le istanze alla migrazione (fase 3)

**Rejected:** Rinomina senza mappa, riferimenti sistemati a mano in ogni istanza

## ADR-014 — Il template contiene l'unione degli agenti delle due famiglie con nomi brevi in inglese (entrano hr, legal, judge; moderator fuori); ogni AGENT.md dichiara le skill di base con context-search sempre presente, controllate in CI; una mappa dei rinomini agenti guida le istanze
_2026-12-04 · at 3b60f00_

**Why:** Un solo set di agenti per tutte le istanze, ognuno con almeno una skill attiva (fase 4, DEC-040 punti 4 e 8)

**Rejected:** Tenere solo gli agenti di company-os; nomi lunghi descrittivi; riga Skill di base senza controllo

## ADR-015 — Quando un messaggio o una risposta tocca numeri o fatti di stato, il supervisore chiede alla persona se passarli da /judge check; configurabile in assistant.judge (ask, always, off; default ask) e ricordato dal gancio
_2026-12-04 · at dc6929d_

**Why:** Numeri e fatti di stato escono solo dopo una verifica scelta dalla persona (fase 4, correzione di Andrea)

**Rejected:** Solo il comando /judge check senza regola; verifica sempre obbligatoria senza opzione

