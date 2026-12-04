# /sales pipeline-review — Report narrativo della pipeline

## Scopo
Analizzare la salute della pipeline in un report datato: copertura rispetto al target, distribuzione,
velocità, rischio, azioni per migliorare il forecast.

## Input
Nessuno; opzionale: segmento o periodo.

## Passi
1. Scansiona `commerciale/opportunities/*.md` (la zona è la fonte di verità della pipeline; il CRM
   esterno è uno specchio).
2. **Calcola la salute**: copertura vs target (obiettivo in `direzione`), distribuzione per stage e
   per segmento, conversione e velocità (da `opened`, `expected-close` e dalla storia attività).
   Probabilità e valore ponderato seguono la mappa degli stage dell'agente, mai a mano.
3. **Incrocia** con il funnel di segmento (`commerciale/target-funnel.md`) per coerenza.
4. **Deal a rischio** (aging 🔴🟠, blocker alto, next-step scaduti) e deal accelerabili.
5. **Dove si concentra il rischio** (stage, owner, segmento) e se la pipeline basta per il target.
6. **Azioni concrete** per migliorare il forecast, ognuna con owner e data.

## Formato output
```markdown
---
zone: commerciale
tier: 🟡
type: pipeline-review
---
# Pipeline review — {YYYY-MM-DD}

## Sintesi (3 righe)    ## Copertura e distribuzione
## Conversione e velocità   ## Deal a rischio / accelerabili
## Concentrazione del rischio   ## Azioni (owner, data)
```

## Cosa non fa
- Non rigenera `PIPELINE.md`: la vista sinottica e istantanea è `/sales board`; questa è un'analisi
  narrativa, datata.
- Non analizza il singolo deal (`/sales deal-review`) e non modifica le opportunità.
- Importi di contratti firmati: solo riferimenti aggregati, mai il dettaglio 🔴.

## Destinazione
Zona `commerciale` → `reviews/pipeline-review-{YYYY-MM-DD}.md`.
Commit (admin): `[sales] review: pipeline {YYYY-MM-DD}`.

## Handoff
Deal strategico o sconto → `ceo` · target di pipeline da rivedere → `finance`.
