# /product roadmap-review — Review della roadmap

## Scopo
Valutare se la roadmap è bilanciata e coerente con la strategia, e proporre aggiustamenti motivati.

## Input
Nessuno; opzionale: orizzonte (default: quarter corrente e successivo).

## Passi
1. **Spec status check** su `prodotto/specs/INDEX.md` (spec stale: chiedi conferma prima di
   procedere, poi aggiorna frontmatter e INDEX).
2. Carica `prodotto/roadmap.md` e vision e OKR da `direzione`.
3. **Mappa ogni iniziativa** ai pilastri strategici; le iniziative che non ne servono nessuno sono un
   finding.
4. **Valuta il bilanciamento**: debito tecnico vs feature, quick win vs scommesse strategiche,
   guidato dai clienti vs guidato dalla visione.
5. **Gap e rischi**: pilastri non coperti, rischi di sequenza e di dipendenza (anche tecniche: chiedi
   a `cto`).
6. **Raccomandazioni di aggiustamento**: max 5, ognuna con trade-off esplicito. Cambi di visione o
   di prezzo sono del CEO.

## Formato output
```markdown
---
zone: prodotto
tier: 🟡
type: roadmap-review
---
# Roadmap review — {YYYY-MM-DD}

## Mappa iniziative → pilastri
## Bilanciamento
## Gap e rischi di sequenza
## Raccomandazioni (max 5, con trade-off)
```

## Cosa non fa
- Non riprioritizza il backlog: quello è `/product prioritize` (RICE).
- Non modifica `roadmap.md`: propone, e la modifica passa dall'approvazione di chi la possiede.
- Non promette date ai partner: solo trimestri.

## Destinazione
Zona `prodotto` → `roadmap-reviews/roadmap-review-{YYYY-MM-DD}.md`.
Commit (admin): `[product] review: roadmap {YYYY-MM-DD}`.

## Handoff
Decisione su visione o priorità strategiche → `ceo` · impatto di sequenza tecnica → `cto`.
