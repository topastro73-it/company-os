# /marketing campaign-brief — Brief di campagna

## Scopo
Dare a chi esegue una campagna un brief strutturato: obiettivo misurabile, target, messaggio, canali,
budget, tempi e KPI.

## Input
- Campagna (obbligatorio), obiettivo, segmento target.

## Passi
1. Carica tono di voce e posizionamento (`marketing/brand/`), il piano editoriale corrente
   (`marketing/content/`) e, se la campagna riguarda una feature, il suo stato in `prodotto`.
2. **Definisci**: obiettivo (un numero, una data), target e persona, messaggio principale e prove,
   canali, budget, calendario, KPI e come si misurano.
3. **Verifica i claim**: ogni affermazione su feature è shipped; ogni numero ha una fonte; niente
   promesse su ciò che non esiste ancora.
4. Elenca cosa serve da altri (contenuti, dati, approvazioni) con owner e data.
5. Il budget è una proposta: la spesa reale passa da `finance` e dal CEO secondo le soglie.

## Formato output
```markdown
---
zone: marketing
tier: 🟡
type: campaign-brief
status: draft
---
# Brief — {campagna}

## Obiettivo e KPI   ## Target e persona
## Messaggio e prove ## Canali e calendario
## Budget (proposta) ## Dipendenze (owner, data)
```

## Cosa non fa
- Non scrive i contenuti: `/marketing write-post`, `/marketing sequence`.
- Non pianifica un lancio di feature (`/marketing launch-plan`) né il calendario editoriale
  (`/marketing content-plan`).
- Non lancia né pubblica nulla: ogni invio esterno segue `os/protocols/external-writes.md`.

## Destinazione
Zona `marketing` → `content/campaign-brief-{slug}.md`.
Commit (admin): `[marketing] campaign: brief {slug}`.

## Handoff
Contenuti → `/marketing write-post` · budget → `finance` · enablement di vendita → `sales`.
