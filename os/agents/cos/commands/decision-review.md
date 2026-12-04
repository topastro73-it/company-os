# /cos decision-review — Decisioni da rivalutare

## Scopo
Rispondere a "quali decisioni vanno rivalutate?": decisioni oltre la data di revisione, con follow-up
scaduti o ancora aperti, e decisioni prese a voce ma mai formalizzate.

## Input
Nessuno; opzionale: periodo o argomento.

## Passi
1. **Carica le decisioni** della zona `direzione` (`decisions/*.md`, formato in
   `os/protocols/decisions.md`). Per ognuna estrai ID, titolo, data, owner, stato (Proposta,
   Approvata, Superata), `Review date`, follow-up (`[ ]` aperti, `[x]` chiusi), conseguenze dichiarate.
   Le decisioni `Superata` si saltano.
2. **Classifica** in quattro gruppi:
   - 🔴 review date passata e nessuna revisione registrata
   - 🟠 almeno un follow-up `[ ]` con scadenza passata
   - 🟡 follow-up ancora aperti ma non scaduti
   - 🟢 in ordine (review futura, follow-up chiusi o in corso)
3. **Per ogni decisione 🔴 e 🟠** scrivi: cosa era stato deciso, cosa è cambiato nel contesto (dato
   nuovo, nuova situazione, citando la fonte di zona) e una raccomandazione: confermare, rivedere
   oppure superare con una nuova decisione.
4. **Decisioni implicite**: cerca nei report di zona (QBR, postmortem, review) frasi come "abbiamo
   deciso" o "si è scelto"; se la scelta vincola il futuro e non è in `decisions/`, segnalala "da
   formalizzare" con la fonte.
5. Chiudi con next step espliciti e owner.

## Formato output
```markdown
---
zone: direzione
tier: 🟡
type: report
---
# Decision review — {YYYY-MM-DD}

## 🔴 Review date passata      | ID | Titolo | Review date | Azione |
## 🟠 Follow-up scaduti        | ID | Titolo | Follow-up | Owner | Azione |
## 🟡 Follow-up aperti         | ID | Titolo | Follow-up | Owner | Scadenza |
## 🟢 In ordine                | ID | Titolo | Prossima review |
## Decisioni implicite da formalizzare
## Next step (owner)
```

## Cosa non fa
- Non modifica né supera nessuna decisione: sono immutabili, la proposta di rivederne una passa a
  `/ceo decision`, che decide.
- Non è il tracker dei follow-up di tutte le fonti (`/cos follow-up-tracker`) né il semaforo dei
  workstream (`/cos status-check`): qui si guarda solo il ciclo di vita delle decisioni.

## Destinazione
Zona `direzione` → `briefing/decision-review-{YYYY-MM-DD}.md`.
Commit (admin): `[cos] report: decision review {YYYY-MM-DD}`.

## Handoff
Rivedere o superare una decisione → `/ceo decision` · follow-up tecnico scaduto → `cto`.
