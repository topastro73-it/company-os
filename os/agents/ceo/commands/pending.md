# /ceo pending — Cosa aspetta il CEO

## Scopo
Elencare in un colpo solo tutto ciò che aspetta il CEO oltre alle approvazioni: promesse scadute o in
scadenza, dati richiesti e non forniti, risposte dovute.

## Input
Nessuno.

## Passi
1. **Scansiona i backlog del CEO** (sola lettura):
   - `direzione/ceo-commitments.md` — promesse aperte e dati richiesti e non forniti
   - `direzione/ceo-cadence.md` — follow-up con scadenza passata
   - `direzione/decisions/` — decisioni in stato `Proposta` che aspettano il CEO
   - `clienti` — partner con alert attivi (dallo snapshot)
2. **Raggruppa per tipo e urgenza**: promesse non mantenute, dati richiesti, follow-up scaduti,
   risposte dovute a persone o agenti, partner in alert.
3. **Rispondi in chat** con una tabella per gruppo (cosa, da quanti giorni, a chi, impatto se resta
   fermo) e il totale delle voci in attesa.
4. Chiudi con: "cosa vuoi chiudere adesso?".

## Cosa non fa
- Non rifà le approvazioni: quelle sono `operating-rhythm` `approvals`.
- Non è lo scadenzario cross-zona di `/cos follow-up-tracker` e non è il briefing di `/ceo start`.
- Non scrive file e non cambia lo stato delle voci: per saltarne una c'è `/ceo skip`.

## Destinazione
Solo chat. Nessun file.
