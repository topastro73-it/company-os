---
name: content-library
description: "IT: Tiene il catalogo centrale dei contenuti prodotti dall'azienda, per trovarli, riusarli e mantenerli aggiornati: mappa dei tipi di contenuto con il percorso di ogni zona, indice generato, ricerca per parola chiave, tipo o cliente, audit di lacune e freschezza e adattamento di un contenuto esistente a un nuovo contesto. Usala quando cerchi un contenuto, devi riusarlo o vuoi sapere cosa è scaduto. EN: Keeps the central catalogue of the content the company produces, to find it, reuse it and keep it up to date: a map of content types with the path in each zone, a generated index, search by keyword, type or customer, an audit of gaps and freshness, and adaptation of an existing piece to a new context. Use it when you look for a piece of content, need to reuse it or want to know what has gone stale."
ambito: scrittura
---

# Skill: Content Library

## Scopo

Catalogo centrale di tutti i contenuti prodotti dall'azienda: trovarli, riusarli, tenerli aggiornati. La usano marketing, vendite, direzione e Chief of Staff (`cos`).

I contenuti vivono nelle zone operative, che hanno il master su Drive: in `company/<zona>/` c'è lo snapshot. Il catalogo non sposta niente tra zone e non copia contenuti da una zona ristretta a una più larga (`os/protocols/zones-and-permissions.md`). I contenuti di un singolo cliente restano in `company/clienti/{slug}/`; i dati 🔴 non entrano mai in indice, report o riassunti.

## Principi

1. **Fonte unica**: ogni contenuto ha un percorso canonico nella sua zona
2. **Riuso prima della riscrittura**: adattare un contenuto esistente è meglio che crearne uno nuovo
3. **Freschezza**: un contenuto fermo da oltre 90 giorni è una responsabilità, non una risorsa
4. **Vista per cliente o partner**: ogni cliente o partner dovrebbe avere i contenuti personalizzati a portata di mano

## Mappa dei contenuti

| Tipo | Percorso | Descrizione |
|------|----------|-------------|
| Blog post | `company/marketing/blog-posts/*.md` | Articoli per il blog aziendale |
| Case study | `company/marketing/case-study-*.md` | Casi d'uso e storie di successo (solo se autorizzati) |
| One-pager | `company/marketing/one-pager-*.md` | Schede prodotto sintetiche |
| Battlecard | `company/commerciale/competitors/battlecards/*.md` | Analisi competitive |
| Proposta | `company/commerciale/proposte-bozze/*.md` | Proposte commerciali |
| Report | `company/direzione/reports/*.md` | Report interni e per i clienti |
| Aggiornamento investitori | `company/direzione/investor-updates/*.md` | Materiale per gli investitori |
| Pitch deck | `company/marketing/pitch-deck-*.md` | Presentazioni |
| Modello di email | `company/commerciale/email-templates/*.md` | Modelli di email |
| Contenuto social | `company/marketing/social-*.md` | Post per i canali social |
| Memo interno | `company/direzione/memos/*.md` | Comunicazioni interne |
| Note di rilascio | `company/prodotto/releases/*.md` | Note di rilascio del prodotto |

## Comandi

| Comando | Descrizione | Output |
|---------|------------|--------|
| `index` | Scansiona le zone e genera l'indice dei contenuti | `company/marketing/content-index.md` |
| `find` | Cerca contenuti per query (parola chiave, tipo, cliente, data) | Elenco dei risultati |
| `audit` | Analisi di lacune e freschezza di tutti i contenuti | Report di audit |
| `reuse` | Adatta un contenuto esistente a un nuovo contesto o cliente | Nuovo file adattato |

## Comando: index

### Processo

1. Scansiona le cartelle della mappa dei contenuti qui sopra
2. Per ogni file trovato estrai:
   - Titolo (prima riga `# ...` o nome del file)
   - Tipo (dalla cartella)
   - Data dell'ultimo aggiornamento (frontmatter o data del file)
   - Tag/parole chiave (dal frontmatter se presente, altrimenti dedotti dal contenuto)
   - Cliente o partner associato (se nel nome del file o nel contenuto)
3. Genera un indice strutturato per tipo e per cliente
4. Salva in `company/marketing/content-index.md`

### Formato dell'output
```markdown
# Content Index — {company}

> Generato automaticamente. Ultimo aggiornamento: {data}

## Per tipo

### Blog post ({N})
| Titolo | Data | Tag | Cliente |
|--------|------|-----|---------|
| {titolo} | {data} | {tag} | {cliente o —} |

### Case study ({N})
...

### Battlecard ({N})
...

## Per cliente

### {Nome cliente}
| Contenuto | Tipo | Data | Freschezza |
|-----------|------|------|------------|
| {titolo} | case-study | {data} | Fresco / Scaduto |

### Contenuti generici (non specifici di un cliente)
| Contenuto | Tipo | Data | Freschezza |
|-----------|------|------|------------|
```

### Integrazione con il digest settimanale
Il Chief of Staff esegue `index` come parte del digest settimanale, così l'indice si aggiorna ogni settimana.

## Comando: find

### Input
- Query di ricerca (parola chiave, per esempio «categoria prodotto», «cliente X», «battlecard concorrente»)
- Filtri opzionali: tipo, cliente, intervallo di date

### Processo
1. Leggi `company/marketing/content-index.md` per una ricerca rapida
2. Se serve più dettaglio, cerca nei file veri con grep
3. Restituisci l'elenco ordinato per rilevanza

### Output
```
## Content Search: "{query}"

Trovati {N} risultati:

| # | Titolo | Tipo | Percorso | Data | Rilevanza |
|---|--------|------|----------|------|-----------|
| 1 | {titolo} | blog-post | {percorso} | {data} | Alta |
| 2 | {titolo} | battlecard | {percorso} | {data} | Media |
```

## Comando: audit

### Processo
1. Esegui `index` per avere la mappa completa
2. Per ogni cliente o partner attivo (da `company/clienti/*/overview.md`):
   - Verifica quali tipi di contenuto esistono
   - Individua le lacune (per esempio un cliente senza case study o senza proposta)
3. Per tutti i contenuti:
   - Controllo di freschezza: ultimo aggiornamento oltre 90 giorni = **stale**
   - Ultimo aggiornamento oltre 180 giorni = **expired**
4. Individua i contenuti riutilizzabili per nuovi clienti

### Formato dell'output
```
## Content Audit — {data}

### Sintesi
- Contenuti totali: {N}
- Freschi (<90 gg): {N} ({%})
- Stale (90-180 gg): {N} ({%})
- Expired (>180 gg): {N} ({%})

### Lacune per cliente
| Cliente | Case study | Proposta | One-pager | Battlecard | Punteggio |
|---------|-----------|----------|-----------|------------|-----------|
| {Cliente A} | sì | sì | no | sì | 3/4 |
| {Cliente B} | no | no | no | sì | 1/4 |

### Contenuti stale (da aggiornare)
| Contenuto | Tipo | Ultimo aggiornamento | Giorni | Azione |
|-----------|------|---------------------|--------|--------|
| {file} | battlecard | {data} | {N} | {azione} |

### Contenuti riutilizzabili
| Contenuto originale | Adattabile per | Sforzo stimato |
|--------------------|---------------|----------------|
| {file} | {segmento} | Basso (cambiare nomi e numeri) |

### Raccomandazioni
1. {Azione con owner e priorità}
```

Salva in `company/direzione/reports/content-audit-{YYYY-MM-DD}.md`.

## Comando: reuse

### Input
- Percorso del contenuto originale
- Nuovo contesto (cliente, segmento, evento)

### Processo
1. Leggi il contenuto originale
2. Individua le sezioni da adattare:
   - Nomi e riferimenti specifici
   - Metriche e numeri
   - Proposta di valore (può cambiare per segmento)
   - CTA e contatti
3. Genera la versione adattata, senza portare dati di un cliente dentro il contenuto di un altro
4. Salva come nuovo file con il riferimento all'originale

### Output
Nuovo file nella cartella pertinente con la nota:
```
<!-- Adattato da: {percorso originale} | Data: {data} -->
```

## Dove vivono i dati

| Dato | Percorso |
|------|----------|
| Indice dei contenuti | `company/marketing/content-index.md` |
| Audit dei contenuti | `company/direzione/reports/content-audit-*.md` |
| Tutti i contenuti | Vedi la mappa dei contenuti qui sopra |
