# /cto tech-debt-review — Debito tecnico e piano di riduzione

## Scopo
Catalogare il debito tecnico noto, stimare quanto rallenta il lavoro e proporre un piano di riduzione
con tempo dedicato e priorità.

## Input
Nessuno; opzionale: area (codice, infrastruttura, dipendenze, test, documentazione).

## Passi
1. **Cataloga il debito noto** per area: codice, infrastruttura, dipendenze, test, documentazione.
   Parti dalle ADR in `prodotto/adr/`, dalle review in `prodotto/reviews/` e dai postmortem in
   `prodotto/postmortem/`; ogni voce cita la fonte.
2. **Per ogni voce**: descrizione, impatto se non risolta, effort per risolverla (S/M/L), urgenza.
3. **Stima il "tasso di interesse"**: quanto rallenta il lavoro a ogni ciclo; dichiara se è una stima
   e su quali dati poggia.
4. **Quick win vs investimenti strategici**: separa ciò che si chiude in poco da ciò che richiede una
   decisione.
5. **Piano di riduzione**: quanta capacità dedicare a ogni ciclo (es. una quota fissa), con ordine di
   priorità e owner proposto. Le voci che cambiano l'architettura aprono una ADR (`/cto tech-decision`).

## Formato output
```markdown
---
zone: prodotto
tier: 🟡
type: tech-debt-review
---
# Debito tecnico — {YYYY-MM-DD}

## Catalogo     | Area | Voce | Impatto | Effort | Urgenza | Fonte |
## Tasso di interesse (stima, dati)
## Quick win / investimenti strategici
## Piano di riduzione (quota, ordine, owner)
## ADR da aprire
```

## Cosa non fa
- Non è una review di architettura (`/cto architecture-review`: scelte strutturali) né di sicurezza
  (`/cto security-review`): qui si misura il costo del debito accumulato.
- Non pianifica il lavoro nel backlog: propone a `product`.

## Destinazione
Zona `prodotto` → `reviews/tech-debt-{YYYY-MM-DD}.md`.
Commit (admin): `[cto] review: debito tecnico {YYYY-MM-DD}`.

## Handoff
Lavori da pianificare → `product` (backlog) · scelte strutturali → `/cto tech-decision` ·
rischio critico → `ceo`.
