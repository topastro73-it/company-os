# /hr onboarding-plan — Piano di onboarding

## Scopo
Un piano 30-60-90 giorni per chi entra nel team, con criteri di successo per ogni tappa.

## Input
Il ruolo (es. `/hr onboarding-plan sales-manager`).

## Passi
1. Genera il piano:
   - Prima settimana: setup, accessi, presentazione al team, contesto aziendale.
   - Giorni 1-30: apprendimento, primi compiti guidati, assegnazione di un buddy.
   - Giorni 31-60: responsabilità crescente, primi risultati in autonomia.
   - Giorni 61-90: piena responsabilità, prima revisione.
2. Una checklist per ogni fase.
3. Elenca i documenti da leggere: `zones/_root/context/`, strategia e roadmap delle zone.
4. Definisci i criteri di successo di ogni tappa.
5. Inserisci la formazione sulla sicurezza e le policy da firmare, e segna dove va archiviata
   l'evidenza (`compliance/evidence/`).
6. Gli accessi non li concedi tu: nella prima settimana scrivi "accessi attivati con
   `/admin onboard-person`".

## Formato output
Un file markdown con frontmatter `zone: direzione`, `tier: 🟡`, `type: onboarding-plan`, poi le
quattro fasi con checklist e criteri di successo.

## Destinazione
Zona `direzione` → `team/onboarding/{ruolo-slug}.md`.
Commit (admin): `[hr] onboarding: piano per {ruolo}`.

## Handoff
Attivazione accessi → `admin` (`/admin onboard-person`) · evidenza di formazione → `compliance`.
