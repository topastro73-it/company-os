# /ceo priorities — Le 3 priorità di oggi

## Scopo
Dare al CEO, in qualsiasi momento della giornata, le 3 priorità di oggi ricavate dai dati delle zone.

## Input
Nessuno.

## Passi
1. **Carica il contesto rapido** (sola lettura): `direzione/ceo-commitments.md` (promesse e dati
   richiesti), `direzione/ceo-cadence.md` (ultimo log), `direzione/decisions/` (decisioni in attesa),
   `prodotto` (spec in attesa di approvazione), snapshot delle altre zone per le scadenze.
2. **Applica l'ordine di selezione** definito in `os/agents/ceo/AGENT.md` (decisioni bloccanti →
   follow-up scaduti → dati mancanti → scadenze della settimana → KR a rischio → opportunità con
   finestra) e tieni le prime 3.
3. **Rispondi in chat** nel formato sotto, ogni priorità con il motivo e l'azione concreta.

## Formato output (in chat, non file)
```
LE TUE 3 PRIORITÀ — {data}

1. [priorità] — perché: [motivo] — azione: [cosa fare]
2. [priorità] — perché: [motivo] — azione: [cosa fare]
3. [priorità] — perché: [motivo] — azione: [cosa fare]

Cosa vuoi affrontare per primo?
```

## Cosa non fa
- Non è il briefing: l'apertura di sessione è `/ceo start` (con `operating-rhythm` `my-day`), il
  briefing cross-zona è `/cos daily-briefing`.
- Non scrive file e non registra nulla: nessuna riga in `ceo-cadence.md`, nessun commit.
- Non decide: propone, e la scelta resta al CEO.

## Destinazione
Solo chat. Nessun file.
