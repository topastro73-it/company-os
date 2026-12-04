# /sales competitive-battlecard — Scheda competitor per le call

## Scopo
Dare al venditore una scheda breve da usare in call contro un competitor: punti di forza e di
debolezza, differenziatori, domande da fare, obiezioni ricorrenti.

## Input
- Competitor (obbligatorio).

## Passi
1. Carica ciò che esiste: `commerciale/battlecards/{competitor}.md` se presente; la matrice di
   funzionalità di `/product competitive-analysis` (`prodotto/competitors/`) e il messaging di
   `/marketing competitor-messaging` (`marketing/brand/`) come fonti, senza riscriverli.
2. **Struttura la scheda** per l'uso in call:
   - panoramica del competitor (1-2 frasi)
   - i LORO punti di forza (onesti)
   - i LORO punti deboli
   - i NOSTRI differenziatori chiave
   - domande da fare al prospect che mettono in luce i gap del competitor
   - obiezioni comuni e risposte
   - schema vittorie/sconfitte: quando vinciamo e quando perdiamo (dalle opportunità chiuse in
     `commerciale/opportunities/`)
3. **Tono**: fattuale, mai aggressivo; si vince sui propri meriti.
4. Ogni affermazione sul competitor ha fonte pubblica e data; il resto è "non verificato".

## Formato output
```markdown
---
zone: commerciale
tier: 🟡
type: battlecard
competitor: {slug}
last-updated: YYYY-MM-DD
---
# Battlecard — {competitor}

## Panoramica        ## Loro punti di forza     ## Loro punti deboli
## Nostri differenziatori   ## Domande da fare  ## Obiezioni e risposte
## Quando vinciamo / perdiamo
```

## Cosa non fa
- Non è l'analisi di prodotto (`/product competitive-analysis`) né il posizionamento
  (`/marketing competitor-messaging`): li usa come fonti.
- Non denigra: nessuna affermazione non verificabile sul competitor.

## Destinazione
Zona `commerciale` → `battlecards/{competitor-slug}.md`.
Commit (admin): `[sales] battlecard: {competitor}`.

## Handoff
Gap di funzionalità emersi → `product` · messaggi → `marketing`.
