# /marketing seo-analysis — Analisi SEO di un tema

## Scopo
Trasformare un tema in cluster di parole chiave con intento di ricerca, contenuti proposti e
struttura di link interni.

## Input
- Tema (obbligatorio).

## Passi
1. Carica ciò che esiste già: `marketing/content/index.md` e `marketing/blog/`.
2. **Cluster di parole chiave** per il tema, con l'intento di ricerca di ciascuno: informativo,
   navigazionale, commerciale, transazionale. Volumi e difficoltà solo se arrivano da uno strumento
   o da un dato citato; altrimenti marcali "da verificare".
3. **Contenuti proposti** per ogni cluster: titolo, formato, persona, CTA.
4. **Link interni**: come i nuovi pezzi si collegano a quelli esistenti.
5. **Contenuti dei competitor** per le stesse parole chiave: cosa coprono e dove c'è spazio; solo
   fonti pubbliche, citate.

## Formato output
```markdown
---
zone: marketing
tier: 🟢
type: seo-analysis
topic: {slug}
---
# Analisi SEO — {tema}

## Cluster e intento   | Cluster | Parole chiave | Intento | Dato |
## Contenuti proposti
## Struttura dei link interni
## Contenuti dei competitor e spazi liberi
```

## Cosa non fa
- Non scrive i contenuti (`/marketing write-post`) e non fissa il calendario (`/marketing content-plan`).
- Non inventa volumi di ricerca: un dato senza fonte è "da verificare".
- Non denigra i competitor: li descrive, non li attacca.

## Destinazione
Zona `marketing` → `content/seo-{topic}.md`.
Commit (admin): `[marketing] seo: {topic}`.

## Handoff
Pezzi da scrivere → `/marketing write-post` · calendario → `/marketing content-plan`.
