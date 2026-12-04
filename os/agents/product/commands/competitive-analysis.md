# /product competitive-analysis — Matrice di funzionalità vs un competitor

## Scopo
Confrontare il prodotto con un competitor sulle funzionalità, per capire dove investire e dove
concedere. È un'analisi di prodotto, non di messaggi né di vendita.

## Input
- Competitor (obbligatorio). Opzionale: ambito (un'area funzionale).

## Passi
1. Carica ciò che esiste già: `prodotto/competitors/` e `prodotto/roadmap.md`.
2. **Profilo del competitor** su fonti pubbliche citate: target, funzionalità, prezzo pubblico, punti
   di forza e di debolezza. Ogni affermazione ha una fonte e una data; ciò che non è verificabile si
   marca "non verificato".
3. **Matrice di funzionalità** (noi vs loro): per ogni funzionalità ✅ presente · 🟡 parziale ·
   ❌ assente, con nota.
4. **Differenziatori e gap**: dove siamo avanti, dove siamo indietro, cosa conta per il segmento.
5. **Raccomandazioni di prodotto**: dove investire, dove concedere, cosa osservare; ognuna con il
   trade-off. Collega le voci a spec o a voci di roadmap esistenti.

## Formato output
```markdown
---
zone: prodotto
tier: 🟡
type: competitive-analysis
competitor: {slug}
---
# Analisi competitiva — {competitor} — {YYYY-MM-DD}

## Profilo (con fonti e date)
## Matrice di funzionalità
| Funzionalità | Noi | {competitor} | Note |
## Differenziatori e gap
## Raccomandazioni di prodotto
```

## Cosa non fa
- Non scrive messaggi di posizionamento: `/marketing competitor-messaging`.
- Non scrive la scheda per le obiezioni di vendita: `/sales competitive-battlecard`.
- Non decide dove investire: propone, la direzione è del CEO.

## Destinazione
Zona `prodotto` → `competitors/{competitor-slug}.md`.
Commit (admin): `[product] competitive: {competitor}`.

## Handoff
Messaggi → `/marketing competitor-messaging` · scheda obiezioni → `/sales competitive-battlecard` ·
investimento strategico → `ceo`.
