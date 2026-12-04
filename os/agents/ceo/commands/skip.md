# /ceo skip — Salta una voce consapevolmente

## Scopo
Permettere al CEO di dire "non ora" a una voce (decisione, dato richiesto, follow-up, promessa) senza
che continui a comparire nei briefing, e senza perderla.

## Input
- La voce da saltare (obbligatoria).

## Passi
1. Identifica la voce (decisione, dato richiesto, follow-up, promessa) e il file che la contiene.
2. **Controlla il tetto**: massimo 3 voci saltate a settimana; oltre, dillo e chiedi conferma
   esplicita. Il riepilogo di fine settimana evidenzia i salti.
3. **Controlla chi aspetta**: se un altro agente era in attesa, segnala "`{agente}` aspettava questo
   per {azione}: procedo senza?" prima di registrare.
4. Registra in `direzione/ceo-commitments.md` la voce come "saltata consapevolmente" con la data.
5. Conferma al CEO in una riga.

## Cosa non fa
- Non cancella nulla: la voce resta archiviata nel file e il CEO può recuperarla.
- Non salta decisioni già registrate in `direzione/decisions/`: quelle sono immutabili.
- Non sostituisce `/ceo pending` (che elenca) né `/cos follow-up-tracker` (che traccia tra zone).

## Destinazione
Zona `direzione` → `ceo-commitments.md` (sezione della voce, stato `skipped`). Nessun report file.
