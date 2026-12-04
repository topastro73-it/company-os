# /sales pricing-quote — Preventivo da listino

## Scopo
Produrre il preventivo di una singola trattativa, con il dettaglio del prezzo, partendo dal listino
ufficiale.

## Input
- Opportunità o account (obbligatorio). Opzionale: utenti, moduli, durata.

## Passi
1. Carica l'opportunità in `commerciale/opportunities/` (valore, stage, requisiti, storia degli
   sconti).
2. **Leggi il listino ufficiale** (`vault/finance/pricing.md`, solo in sessione admin; regole di
   packaging e sconti nella skill `pricing-strategy`). Non esiste un listino? Fermati: chiedi a
   `/finance pricing-model` o al CEO, non inventare prezzi.
3. **Scegli il livello** adatto al cliente (dimensione, utenti, funzionalità necessarie) e calcola il
   prezzo dal listino.
4. **Applica solo gli sconti standard** previsti dal listino (es. pagamento annuale, pluriennale).
   Qualsiasi altro sconto, o un deal sopra la soglia del CEO, non si applica: si segnala come
   richiesta e va a `ceo`.
5. **Scrivi il preventivo** con il dettaglio (voci, quantità, prezzo, sconti, totale, validità).
6. Coerenza: ogni voce rimanda al listino; le funzionalità incluse sono quelle disponibili in `prodotto`.

## Formato output
```markdown
---
zone: commerciale
tier: 🟡
type: quote
opportunity: {opp-slug}
status: draft
---
# Preventivo — {Cliente} — {data}

## Voci          | Voce | Quantità | Prezzo di listino | Sconto standard | Totale |
## Condizioni    (durata, validità, pagamento)
## Sconti richiesti fuori listino (se presenti, in attesa di `ceo`)
```

## Cosa non fa
- Non fissa né cambia il listino: quello è di `finance` e del CEO (skill `pricing-strategy`).
- Non è il modello economico del prezzo (`/finance pricing-model`) né la proposta completa
  (`/sales proposal`).
- Non approva sconti e non invia nulla al cliente: l'invio segue PREPARE → APPROVE → EXECUTE
  (`os/protocols/external-writes.md`).

## Destinazione
Bozza: zona `commerciale` → `proposte-bozze/quote-{opp-slug}-vN.md`.
Finale consegnato: zona `clienti/{slug}` → `quote-{YYYY-MM-DD}.md`.
Commit (admin): `[sales] quote: {opp-slug}`.

## Handoff
Sconto fuori listino o deal sopra soglia → `ceo` · listino mancante → `finance` ·
contratto → `compliance`.
