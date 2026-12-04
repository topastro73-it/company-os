# /legal ip-review — Revisione della proprietà intellettuale

## Scopo
Sapere cosa l'azienda possiede in termini di proprietà intellettuale, come è protetto e dove sono i rischi.

## Input
Nessuno. Cadenza consigliata: annuale.

## Passi
1. Inventario: codice sorgente, marchi, brevetti, segreti commerciali, contenuti.
2. Stato di protezione: cosa è protetto, cosa no, cosa dovrebbe esserlo.
3. Rischi: licenze delle dipendenze open source, cessione della proprietà intellettuale da fondatori
   e collaboratori esterni, accordi di riservatezza con le persone. I contratti firmati si citano
   per riferimento, mai per contenuto.
4. Raccomandazioni: registrazioni da fare, accordi da firmare, controlli da pianificare.

## Formato output
Un file markdown con frontmatter `zone: compliance`, `tier: 🟡`, `type: ip-review`, poi inventario,
stato di protezione, rischi e raccomandazioni con owner e scadenza. In fondo il disclaimer.

## Destinazione
Zona `compliance` → `legal/ip-review-{YYYY-MM-DD}.md`.
Commit (admin): `[legal] ip: revisione proprietà intellettuale {YYYY-MM-DD}`.

## Handoff
Licenze del codice → `cto` · accordi con le persone → `hr` · costo delle registrazioni → `finance`.
