---
name: content-library
description: "IT: Tiene il catalogo centrale dei contenuti prodotti dall'azienda, per trovarli, riusarli e mantenerli aggiornati: mappa dei tipi di contenuto con il percorso di ogni zona, indice generato, ricerca per parola chiave, tipo o cliente, audit di lacune e freschezza e adattamento di un contenuto esistente a un nuovo contesto. Usala quando cerchi un contenuto, devi riusarlo o vuoi sapere cosa è scaduto. EN: Keeps the central catalogue of the content the company produces, to find it, reuse it and keep it up to date: a map of content types with the path in each zone, a generated index, search by keyword, type or customer, an audit of gaps and freshness, and adaptation of an existing piece to a new context. Use it when you look for a piece of content, need to reuse it or want to know what has gone stale."
ambito: scrittura
---

# Skill: Content Library

## Purpose

Central catalogue of all content the company produces: find it, reuse it, keep it up to date. Used by marketing, sales, leadership and the Chief of Staff (`cos`).

Content lives in the operational zones, which are Drive-master: `company/<zone>/` holds the snapshot. The catalogue moves nothing between zones and never copies content from a restricted zone to a wider one (`os/protocols/zones-and-permissions.md`). Content for a single customer stays in `company/clienti/{slug}/`; 🔴 data never enters an index, report or summary.

## Principles

1. **Single source**: every piece of content has a canonical path in its zone
2. **Reuse before rewriting**: adapting an existing piece beats creating a new one
3. **Freshness**: content untouched for over 90 days is a liability, not an asset
4. **Per-customer or partner view**: each customer or partner should have tailored content at hand

## Content map

| Type | Path | Description |
|------|------|-------------|
| Blog post | `company/marketing/blog-posts/*.md` | Articles for the company blog |
| Case study | `company/marketing/case-study-*.md` | Use cases and success stories (only if authorised) |
| One-pager | `company/marketing/one-pager-*.md` | Short product sheets |
| Battlecard | `company/commerciale/competitors/battlecards/*.md` | Competitive analyses |
| Proposal | `company/commerciale/proposte-bozze/*.md` | Commercial proposals |
| Report | `company/direzione/reports/*.md` | Internal and customer reports |
| Investor update | `company/direzione/investor-updates/*.md` | Material for investors |
| Pitch deck | `company/marketing/pitch-deck-*.md` | Presentations |
| Email template | `company/commerciale/email-templates/*.md` | Email templates |
| Social content | `company/marketing/social-*.md` | Posts for social channels |
| Internal memo | `company/direzione/memos/*.md` | Internal communications |
| Release notes | `company/prodotto/releases/*.md` | Product release notes |

## Commands

| Command | Description | Output |
|---------|------------|--------|
| `index` | Scans the zones and generates the content index | `company/marketing/content-index.md` |
| `find` | Searches content by query (keyword, type, customer, date) | List of results |
| `audit` | Gap and freshness analysis of all content | Audit report |
| `reuse` | Adapts existing content to a new context or customer | New adapted file |

## Command: index

### Process

1. Scan the folders of the content map above
2. For each file found, extract:
   - Title (first `# ...` line or file name)
   - Type (from the folder)
   - Last update date (frontmatter or file date)
   - Tags/keywords (from frontmatter if present, otherwise inferred from the content)
   - Associated customer or partner (if in the file name or content)
3. Generate an index structured by type and by customer
4. Save in `company/marketing/content-index.md`

### Output format
```markdown
# Content Index — {company}

> Generated automatically. Last update: {date}

## By type

### Blog posts ({N})
| Title | Date | Tags | Customer |
|-------|------|------|----------|
| {title} | {date} | {tags} | {customer or —} |

### Case studies ({N})
...

### Battlecards ({N})
...

## By customer

### {Customer name}
| Content | Type | Date | Freshness |
|---------|------|------|-----------|
| {title} | case-study | {date} | Fresh / Stale |

### Generic content (not customer-specific)
| Content | Type | Date | Freshness |
|---------|------|------|-----------|
```

### Weekly digest integration
The Chief of Staff runs `index` as part of the weekly digest, so the index updates every week.

## Command: find

### Input
- Search query (keyword, for example «product category», «customer X», «competitor battlecard»)
- Optional filters: type, customer, date range

### Process
1. Read `company/marketing/content-index.md` for a quick search
2. If more detail is needed, search the real files with grep
3. Return the list sorted by relevance

### Output
```
## Content Search: "{query}"

Found {N} results:

| # | Title | Type | Path | Date | Relevance |
|---|-------|------|------|------|-----------|
| 1 | {title} | blog-post | {path} | {date} | High |
| 2 | {title} | battlecard | {path} | {date} | Medium |
```

## Command: audit

### Process
1. Run `index` to get the full map
2. For each active customer or partner (from `company/clienti/*/overview.md`):
   - Check which content types exist
   - Identify gaps (for example a customer with no case study or no proposal)
3. For all content:
   - Freshness check: last update over 90 days = **stale**
   - Last update over 180 days = **expired**
4. Identify content that can be reused for new customers

### Output format
```
## Content Audit — {date}

### Summary
- Total content: {N}
- Fresh (<90 days): {N} ({%})
- Stale (90-180 days): {N} ({%})
- Expired (>180 days): {N} ({%})

### Gaps per customer
| Customer | Case study | Proposal | One-pager | Battlecard | Score |
|----------|-----------|----------|-----------|------------|-------|
| {Customer A} | yes | yes | no | yes | 3/4 |
| {Customer B} | no | no | no | yes | 1/4 |

### Stale content (to update)
| Content | Type | Last update | Days | Action |
|---------|------|-------------|------|--------|
| {file} | battlecard | {date} | {N} | {action} |

### Reusable content
| Original content | Adaptable for | Estimated effort |
|------------------|---------------|------------------|
| {file} | {segment} | Low (change names and numbers) |

### Recommendations
1. {Action with owner and priority}
```

Save in `company/direzione/reports/content-audit-{YYYY-MM-DD}.md`.

## Command: reuse

### Input
- Path of the original content
- New context (customer, segment, event)

### Process
1. Read the original content
2. Identify the sections to adapt:
   - Specific names and references
   - Metrics and numbers
   - Value proposition (may change by segment)
   - CTA and contacts
3. Generate the adapted version, without carrying one customer's data into another's content
4. Save as a new file with a reference to the original

### Output
New file in the relevant folder with the note:
```
<!-- Adapted from: {original path} | Date: {date} -->
```

## Where the data lives

| Data | Path |
|------|------|
| Content index | `company/marketing/content-index.md` |
| Content audit | `company/direzione/reports/content-audit-*.md` |
| All content | See the content map above |
