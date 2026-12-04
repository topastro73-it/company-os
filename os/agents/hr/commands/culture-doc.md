# /hr culture-doc — Documento di cultura

## Scopo
Scrivere o aggiornare il documento che dice come lavora l'azienda e cosa si aspetta dalle persone.

## Input
Nessuno. Se `team/culture.md` esiste, si aggiorna senza perdere le parti già approvate.

## Passi
1. Carica `zones/_root/context/` (azienda, valori, principi) come base.
2. Articola: missione, valori, come lavoriamo, cosa ci aspettiamo, cosa offriamo.
3. Includi principi di comunicazione, decisioni, feedback e la politica di lavoro da remoto o
   in sede, se l'azienda ne ha una.
4. Tono autentico, non da manuale HR generico: deve suonare come l'azienda.
5. Se il documento esisteva, elenca in cima cosa è cambiato.

## Formato output
Un file markdown con frontmatter `zone: direzione`, `tier: 🟡`, `type: culture`, poi le sezioni del passo 2 e 3.

## Destinazione
Zona `direzione` → `team/culture.md` (approvazione del CEO prima di condividerlo fuori dal team).
Commit (admin): `[hr] culture: documento di cultura`.

## Handoff
Approvazione → `ceo` · versione esterna (sito, annunci) → `marketing`.
