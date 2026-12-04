# /sales objection-handler — Risposta a un'obiezione

## Scopo
Preparare una risposta strutturata a un'obiezione di un prospect, partendo da quella reale sotto
quella espressa.

## Input
- L'obiezione (obbligatorio). Opzionale: opportunità e segmento.

## Passi
1. **Individua l'obiezione reale** sotto quella espressa (prezzo, rischio, tempi, fiducia,
   alternativa, priorità interna).
2. **Costruisci la risposta** in quattro mosse: riconosci → riformula → evidenza → ponte verso il
   passo successivo.
3. **Evidenza solo verificabile**: dati e prove citati con la fonte (zona `clienti`, `prodotto`,
   `compliance`); nessuna promessa su funzionalità o date non approvate da `product`.
4. **Proponi l'azione di follow-up** con owner e data.
5. Se l'obiezione riguarda un competitor, usa la scheda di `/sales competitive-battlecard` se esiste.

## Formato output
```markdown
---
zone: commerciale
tier: 🟡
type: objection
---
# Obiezione — {sintesi}

## Obiezione reale   ## Risposta (riconosci · riformula · evidenza · ponte)
## Evidenze (fonte)  ## Follow-up (owner, data)
```

## Cosa non fa
- Non denigra i competitor e non promette ciò che non esiste.
- Non applica sconti: se l'obiezione è sul prezzo la leva non è lo sconto ma il valore, e ogni sconto
  passa da `ceo`.
- Non sostituisce `/sales deal-review` (analisi strategica del deal) né la proposta.

## Destinazione
Zona `commerciale` → `battlecards/objection-{slug}.md`.
Commit (admin): `[sales] enablement: obiezione {slug}`.

## Handoff
Feature richiesta come condizione → `product` · sconto → `ceo` · requisito di certificazione →
`compliance`.
