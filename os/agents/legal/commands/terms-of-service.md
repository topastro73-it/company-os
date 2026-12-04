# /legal terms-of-service — Termini di servizio e privacy policy

## Scopo
Preparare o rivedere i termini di servizio e la privacy policy del prodotto.

## Input
Nessuno. Se i documenti esistono in `compliance/legal/`, si rivedono senza perdere le clausole già approvate.

## Passi
1. Carica `zones/_root/context/COMPANY.md`: tipo di servizio, dati trattati, mercato di riferimento.
2. Genera i termini con le sezioni: definizioni, uso del servizio, account, pagamenti, livelli di
   servizio, limitazione di responsabilità, proprietà intellettuale, cessazione, legge applicabile.
3. Genera la privacy policy: dati raccolti, finalità, base legale, diritti degli utenti, contatti
   del responsabile della protezione dei dati se previsto.
4. Specifica giurisdizione e legge applicabile.
5. Disclaimer in testa: bozza da validare con un professionista prima della pubblicazione.

## Formato output
Due file markdown con frontmatter `zone: compliance`, `tier: 🟡`, `type: terms-of-service` e
`type: privacy-policy`, con le sezioni dei passi 2 e 3.

## Destinazione
Zona `compliance` → `legal/terms-of-service.md` e `legal/privacy-policy.md`.
La pubblicazione sul sito è una scrittura esterna: PREPARE → APPROVE → EXECUTE
(`os/protocols/external-writes.md`).
Commit (admin): `[legal] docs: termini di servizio e privacy policy`.

## Handoff
Approvazione → `ceo` · pubblicazione sul sito → `marketing` · funzioni che trattano dati → `cto`.
