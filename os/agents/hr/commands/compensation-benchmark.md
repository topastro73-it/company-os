# /hr compensation-benchmark — Benchmark retributivo 🔴

## Scopo
Un benchmark retributivo per un ruolo: fasce di mercato, equity, benefit.

## Input
Il ruolo (es. `/hr compensation-benchmark product-designer`).

## Passi
1. Verifica di essere in sessione admin: i dati retributivi sono 🔴 e vivono solo in `vault/hr/`.
   Altrimenti fermati e dillo.
2. Definisci livello, sede, settore e stadio dell'azienda, leggendoli da `zones/_root/context/COMPANY.md`.
3. Ricerca le fasce di mercato (base, variabile, equity); cita le fonti e la data.
4. Proponi la fascia per l'azienda, il pacchetto di equity e i benefit.
5. Confronta con il budget disponibile: se serve, passa a `finance` solo l'aggregato, non i
   compensi nominativi.
6. Se esiste una decisione registrata su compensi o struttura per questo ruolo, citala e di'
   cosa cambia.

## Formato output
Un file markdown con frontmatter `tier: 🔴`, `type: compensation-benchmark`, poi fasce, equity,
benefit, fonti e data.

## Destinazione
`vault/hr/comp-benchmark-{ruolo-slug}.md` (mai in una zona condivisa; nei documenti di
direzione si citano solo fasce approvate e aggregati).
Commit (admin): `[hr] compensation: benchmark per {ruolo}`.

## Handoff
Fascia da approvare → `ceo` · impatto sul budget → `finance` (solo aggregati).
