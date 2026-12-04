---
name: qonto-banking
description: "IT: Integra Qonto, la banca online, tramite API v2: legge saldi e movimenti bancari, scarica i movimenti del mese con un report e li riconcilia con i dati di fatturazione, con credenziali nel portachiavi e mai nel repository. Usala quando serve conoscere la cassa, sincronizzare i movimenti o riconciliare incassi e pagamenti; ricorda che i conti esterni vanno letti a parte. EN: Integrates Qonto, the online bank, through its API v2: it reads balances and bank transactions, downloads the month's transactions with a report and reconciles them with invoicing data, with credentials kept in the keychain and never in the repository. Use it when you need the cash position, to sync transactions or to reconcile collections and payments; remember external accounts must be read separately."
ambito: finanza
---

# Qonto Skill

Integrazione con Qonto (banca online) via API v2.
Sincronizza saldi, movimenti bancari e riconcilia con i dati fatturazione.
Usata da CFO, CEO, Chief of Staff.

## Prerequisiti

Credenziali memorizzate in **macOS Keychain** (encrypted, mai nel repo).

**Setup one-time** (eseguire manualmente, una sola volta per macchina):

```bash
security add-generic-password -a "qonto" -s "QONTO_LOGIN"  -w "<qonto-login>" -U
security add-generic-password -a "qonto" -s "QONTO_SECRET" -w "<secret-da-qonto>" -U
```

La secret key si recupera da Qonto → Integrazioni → API key.

Script: `scripts/integrations/bank-qonto.sh` (wrapper) → `scripts/integrations/bank_qonto_sync.py`
Dipendenze: **nessuna**, solo standard library. Sono esempi funzionanti inclusi nel template
(`scripts/integrations/README.md`): se usi Qonto funzionano così come sono, altrimenti sono un
modello da adattare alla tua banca.

> ⚠️ **Copertura di `balance`**: `GET /v2/organization` restituisce **solo i conti Qonto**. **Non**
> include i conti esterni collegati via Open Banking, che vanno letti a parte: l'elenco è in
> `config/integrations.yaml`, campo `external_accounts` della sezione della banca. Se lì ci sono
> conti, il totale stampato da
> `balance` non è la cassa aziendale.
>
> ⚠️ Cloudflare davanti a Qonto rifiuta lo User-Agent di default di `urllib` con un errore 1010:
> lo script ne imposta uno esplicito. Un 403 con `error_code 1010` **non** è un problema di
> credenziali.

Il wrapper bash legge le credenziali dal Keychain ed esporta le env vars al
processo Python. Niente credenziali in chiaro nel repo: i nomi delle variabili sono censiti in `config/integrations.yaml`.

## Comandi

| Comando | Descrizione | Output |
|---------|------------|--------|
| `sync-balance` | Legge saldi conti Qonto | Aggiorna `vault/finance/cashflow.md` sezione saldi |
| `sync-transactions` | Scarica movimenti del mese | Report movimenti + aggiorna cashflow |
| `reconcile` | Incrocia movimenti con le fatture | Identifica fatture incassate / pagamenti non riconciliati |

> ⚠️ `reconcile` è un comando **dell'agente**, non dello script: l'incrocio lo fa l'agente leggendo
> movimenti e fatture. Lo script di esempio espone solo `balance` e `transactions`.

## Agenti autorizzati

Finance (owner), CEO, Chief of Staff

## Flusso standard

Comando wrapper (legge Keychain automaticamente):

```bash
bash scripts/integrations/bank-qonto.sh balance                    # saldi conti
bash scripts/integrations/bank-qonto.sh transactions --month 2026-04
```

Invocazione agente:
```
/finance qonto-banking sync-balance           # ogni lunedi — aggiorna saldo in cashflow.md
/finance qonto-banking sync-transactions      # ogni lunedi — scarica movimenti mese
/finance qonto-banking reconcile              # dopo sync-invoices FIC — incrocia fatture con incassi
```

## Note API

- Base URL: `https://thirdparty.qonto.com/v2`
- Auth: `Authorization: {login}:{secret}` (NO base64)
- Rate limit: 1.000 req/10s, 10.000 req/10min
- Pagination: `limit` + `offset`, max 10.000 risultati per query
- Conti: Conto principale (main) + Marketing
