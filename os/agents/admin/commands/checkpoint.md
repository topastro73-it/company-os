# /admin checkpoint — Punto di ripristino con tag

## Scopo
Creare un tag annotato `vX.Y.Z` sulla versione corrente del changelog, per avere un punto a cui
tornare con `/admin rollback`. Attua la sezione "Checkpoint" di `os/protocols/changelog.md`: lì
stanno quando proporlo (cambi MINOR o MAJOR) e cosa è un checkpoint; qui solo i passi.

## Input
- Opzionale: una descrizione breve del checkpoint.

## Passi
1. **Repo pulito**: `git status --short` deve essere vuoto. Se no, elenca i file e fermati: prima si
   committa (con entry di changelog, come da protocollo).
2. **Versione**: è quella in testa a `system/CHANGELOG.md`. Se esiste già un tag `vX.Y.Z` per quella
   versione, fermati: il checkpoint c'è già (i tag non si sovrascrivono).
3. **PREPARE**: mostra cosa farai: tag `vX.Y.Z` sul commit corrente (SHA breve), messaggio
   `checkpoint: vX.Y.Z — {data} — {descrizione}`.
4. **APPROVE**: aspetta il via del founder. Nessuna conferma, nessun tag.
5. **EXECUTE (locale)**: `git tag -a vX.Y.Z -m "<messaggio>"`.
6. **Push del tag**: chiedi una seconda conferma separata; solo dopo `git push origin vX.Y.Z`. Mai
   `--force`, mai spostare o cancellare un tag già pubblicato.
7. Conferma in due righe: versione, SHA, e il comando per tornare (`/admin rollback vX.Y.Z`).

## Cosa non fa
- Non scrive nel changelog né committa nulla: il tag non cambia i file.
- Non pubblica su Drive: per quello c'è `/admin publish`.
- Non duplica `/admin changelog`, che registra la modifica e fissa la versione.

## Destinazione
Tag git `vX.Y.Z` (locale, poi remoto solo dopo conferma). Nessun file.

## Handoff
Distribuire la versione taggata → `/admin publish` · tornare a un tag → `/admin rollback`.
