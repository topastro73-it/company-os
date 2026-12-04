# /product write-epic — Epic

## Scopo
Raggruppare più spec e task in un epic con outcome, scope e Definition of Done a livello di epic.

## Input
- L'epic da scrivere (obbligatorio).

## Passi
1. **Spec status check** su `prodotto/specs/INDEX.md` (stale: chiedi conferma, poi aggiorna).
2. **Carica il contesto**: vision e OKR da `direzione` per l'allineamento strategico,
   `prodotto/roadmap.md` per la posizione nella roadmap, segmenti e utenti coinvolti, PRD correlate in
   `prodotto/specs/`.
3. **Scrivi l'epic**:
   - **Perché**: problema di business o di prodotto
   - **Outcome atteso**: una frase, dal punto di vista dell'utente e del business
   - **Utenti coinvolti**: quali livelli di utente (vedi `os/agents/product/AGENT.md`)
   - **Scope**: in scope e out of scope espliciti
   - **Feature task**: user story con priorità e link alle spec esistenti
   - **Dipendenze funzionali**: cosa deve essere già operativo (funzionale, non tecnico)
   - **Vincoli**: compliance, UX, performance, scadenza (in trimestri)
   - **Definition of Done** a livello di epic
4. **Collega le PRD** già scritte per i task inclusi; per quelle mancanti proponi `/product write-spec`.
5. Aggiorna `prodotto/specs/INDEX.md`.

## Formato output
```markdown
---
zone: prodotto
tier: 🟡
type: epic
status: draft
last-updated: YYYY-MM-DD
---
# Epic — {nome}
## Perché            ## Outcome atteso
## Utenti coinvolti  ## Scope (in / out)
## Feature task      | Task | Priorità | Spec |
## Dipendenze funzionali   ## Vincoli
## Definition of Done
```

## Cosa non fa
- Non scrive le PRD dei task (`/product write-spec`) e non riprioritizza il backlog (`/product
  prioritize`).
- Non crea l'epic su ClickUp: quella scrittura è `/product sync-clickup`, con PREPARE → APPROVE →
  EXECUTE (`os/protocols/external-writes.md`).

## Destinazione
Zona `prodotto` → `specs/epic-{slug}.md`.
Commit (admin): `[product] epic: {nome}`.

## Handoff
Dipendenze tecniche e stima complessiva → `cto` · tracking operativo → `cos`.
