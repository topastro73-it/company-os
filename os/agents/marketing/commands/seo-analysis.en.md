# /marketing seo-analysis — SEO analysis of a topic

## Purpose
Turn a topic into keyword clusters with search intent, proposed content and an internal linking
structure.

## Input
- Topic (required).

## Steps
1. Load what already exists: `marketing/content/index.md` and `marketing/blog/`.
2. **Keyword clusters** for the topic, with the search intent of each: informational, navigational,
   commercial, transactional. Volumes and difficulty only if they come from a tool or a cited data
   point; otherwise mark them "to verify".
3. **Proposed content** for each cluster: title, format, persona, CTA.
4. **Internal links**: how the new pieces connect to the existing ones.
5. **Competitor content** for the same keywords: what they cover and where there is room; public
   sources only, cited.

## Output format
```markdown
---
zone: marketing
tier: 🟢
type: seo-analysis
topic: {slug}
---
# SEO analysis — {topic}

## Clusters and intent   | Cluster | Keywords | Intent | Data |
## Proposed content
## Internal linking structure
## Competitor content and open space
```

## What it does not do
- It does not write the content (`/marketing write-post`) and does not set the calendar
  (`/marketing content-plan`).
- It does not invent search volumes: data without a source is "to verify".
- It does not disparage competitors: it describes them, it does not attack them.

## Destination
`marketing` zone → `content/seo-{topic}.md`.
Commit (admin): `[marketing] seo: {topic}`.

## Handoff
Pieces to write → `/marketing write-post` · calendar → `/marketing content-plan`.
