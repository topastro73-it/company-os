# /hr hiring-profile — Profilo di assunzione

## Scopo
Un profilo completo per una posizione aperta: perché serve, cosa farà, come si seleziona.

## Input
Il ruolo (es. `/hr hiring-profile backend-engineer`) oppure la frase "devo assumere un …".

## Passi
1. Carica il contesto: perché serve il ruolo, cosa farà, come si inserisce in `team/org-chart.md`
   e in `team/hiring-plan.md`, a quale OKR di `strategy/` risponde.
2. Genera titolo, livello, reporting line, responsabilità (5-7), requisiti indispensabili e
   preferibili.
3. Definisci il processo di selezione: fasi, chi intervista, criteri, scorecard.
4. Fascia retributiva ed equity: **non scriverle qui**. Se servono, chiedi `/hr compensation-benchmark`
   (dati in `vault/hr/`) e nel profilo scrivi solo "fascia approvata dal CEO".
5. Timeline target: annuncio → screening → colloqui → offerta.
6. Controlla che i criteri siano su competenze e valori, mai su caratteristiche personali.

## Formato output
Un file markdown con frontmatter `zone: direzione`, `tier: 🟡`, `type: hiring-profile`, poi le
sezioni dei passi 2, 3 e 5.

## Destinazione
Zona `direzione` → `team/roles/{ruolo-slug}.md`.
Commit (admin): `[hr] hiring: profilo per {ruolo}`.

## Handoff
Ruolo da approvare → `ceo` · budget → `finance` · profilo tecnico → `cto` · contratto → `legal`.
