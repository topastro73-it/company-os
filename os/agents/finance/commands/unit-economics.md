# /finance unit-economics — Unit economics

## Scopo
Calcolare quanto costa acquisire un cliente e quanto vale, e dove intervenire per migliorare.

## Input
Nessuno; opzionale: canale o segmento.

## Passi
1. **Carica i dati**: costi commerciali e di marketing, nuovi clienti per periodo (zone
   `commerciale` e `marketing`), ricavi ricorrenti e churn, margine lordo da `vault/finance/`.
2. **Calcola**: costo di acquisizione (per canale se i dati lo permettono), valore nel tempo, rapporto
   tra i due, tempo di rientro, margine lordo per cliente. Ogni formula è scritta nel report.
3. **Confronta con riferimenti di settore** solo se la fonte è citata; altrimenti non confrontare.
4. **Leve**: ridurre il costo di acquisizione, aumentare il valore, ridurre il churn, ognuna con
   l'effetto stimato.
5. **Andamento** mese su mese, con i dati mancanti dichiarati.

## Formato output
```markdown
---
zone: finance
tier: 🔴
type: unit-economics
---
# Unit economics — {YYYY-MM-DD}
## Metriche   | Metrica | Valore | Formula | Fonte |
## Confronto (con fonte) e andamento
## Leve per migliorare
## Dati mancanti
```

## In cosa differisce
Non è il modello finanziario (`/finance financial-model`, che proietta conto economico e cassa) né le
metriche di salute della base clienti (skill `metrics-tracking`): qui si misura il singolo cliente.

## Destinazione
Zona `finance` (🔴) → `vault/finance/reports/unit-economics-{YYYY-MM-DD}.md`.
Commit (admin): `[finance] metrics: unit economics {YYYY-MM-DD}`.

## Handoff
Leve su acquisizione → `sales` e `marketing` · leve su churn → `delivery`.
