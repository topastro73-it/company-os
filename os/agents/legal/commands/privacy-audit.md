# /legal privacy-audit — Audit privacy e GDPR

## Scopo
Capire quali dati personali l'azienda tratta, su quale base legale, con quali rischi.

## Input
Nessuno. Cadenza consigliata: annuale, o dopo una nuova funzione che tratta dati personali.

## Passi
1. Mappa i dati personali: cosa si raccoglie, dove si salva, chi vi accede, per quanto tempo
   (da `zones/_root/context/` e `compliance/`).
2. Valuta la base legale di ogni trattamento (consenso, contratto, legittimo interesse).
3. Verifica: informativa aggiornata, consenso per i cookie, accordi con i fornitori (DPA),
   politica di conservazione dei dati. I DPA si leggono soltanto: la loro verifica resta a `compliance`. Un fornitore senza valutazione è un flag: handoff a
   `/compliance vendor-assessment`.
4. Elenca gap e rischi per gravità, ognuno con un'azione, un owner e una scadenza.
5. Proponi il piano di rimedio.

## Formato output
Un file markdown con frontmatter `zone: compliance`, `tier: 🟡`, `type: privacy-audit`, poi mappa dei
trattamenti, basi legali, gap per gravità e piano di rimedio. In fondo il disclaimer: "Analisi
interna. Falla validare da un professionista."

## Destinazione
Zona `compliance` → `legal/privacy-audit-{YYYY-MM-DD}.md`.
Commit (admin): `[legal] privacy: audit GDPR {YYYY-MM-DD}`.

## Handoff
Gap tecnici → `cto` · fornitori → `compliance` · rischi critici → `ceo`.
