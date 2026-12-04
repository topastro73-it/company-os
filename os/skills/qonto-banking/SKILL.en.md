---
name: qonto-banking
description: "IT: Integra Qonto, la banca online, tramite API v2: legge saldi e movimenti bancari, scarica i movimenti del mese con un report e li riconcilia con i dati di fatturazione, con credenziali nel portachiavi e mai nel repository. Usala quando serve conoscere la cassa, sincronizzare i movimenti o riconciliare incassi e pagamenti; ricorda che i conti esterni vanno letti a parte. EN: Integrates Qonto, the online bank, through its API v2: it reads balances and bank transactions, downloads the month's transactions with a report and reconciles them with invoicing data, with credentials kept in the keychain and never in the repository. Use it when you need the cash position, to sync transactions or to reconcile collections and payments; remember external accounts must be read separately."
ambito: finanza
---

# Qonto Skill

Integration with Qonto (online bank) via API v2.
Syncs balances and bank transactions, and reconciles them with invoicing data.
Used by Finance, CEO, Chief of Staff.

## Prerequisites

Credentials stored in **macOS Keychain** (encrypted, never in the repo).

**One-time setup** (run manually, once per machine):

```bash
security add-generic-password -a "qonto" -s "QONTO_LOGIN"  -w "<qonto-login>" -U
security add-generic-password -a "qonto" -s "QONTO_SECRET" -w "<secret-da-qonto>" -U
```

The secret key can be retrieved from Qonto → Integrations → API key.

Scripts: `scripts/integrations/bank-qonto.sh` (wrapper) → `scripts/integrations/bank_qonto_sync.py`
Dependencies: **none**, standard library only. These are working examples shipped with the template
(`scripts/integrations/README.md`): if you use Qonto they work as they are, otherwise they are a
model to adapt to your own bank.

> ⚠️ **`balance` coverage**: `GET /v2/organization` returns **only Qonto accounts**. It does **not**
> include external accounts linked via Open Banking, which must be read separately: the list is in
> `config/integrations.yaml`, field `external_accounts` of the bank's section. If any accounts are
> listed there, the total
> printed by `balance` is not the company's cash position.
>
> ⚠️ Cloudflare in front of Qonto rejects `urllib`'s default User-Agent with a 1010 error:
> the script sets an explicit one. A 403 with `error_code 1010` is **not** a credentials
> problem.

The bash wrapper reads the credentials from the Keychain and exports the env vars to the
Python process. No plaintext credentials in the repo: the variable names are catalogued in `config/integrations.yaml`.

## Commands

| Command | Description | Output |
|---------|------------|--------|
| `sync-balance` | Reads Qonto account balances | Updates `vault/finance/cashflow.md` balances section |
| `sync-transactions` | Downloads the month's transactions | Transactions report + updates cashflow |
| `reconcile` | Cross-matches transactions with invoices | Identifies collected invoices / unreconciled payments |

> ⚠️ `reconcile` is an **agent** command, not a script one: the agent does the matching by reading
> transactions and invoices. The example script only exposes `balance` and `transactions`.

## Authorized agents

Finance (owner), CEO, Chief of Staff

## Standard flow

Wrapper command (reads Keychain automatically):

```bash
bash scripts/integrations/bank-qonto.sh balance                    # account balances
bash scripts/integrations/bank-qonto.sh transactions --month 2026-04
```

Agent invocation:
```
/finance qonto-banking sync-balance           # every Monday — updates balance in cashflow.md
/finance qonto-banking sync-transactions      # every Monday — downloads the month's transactions
/finance qonto-banking reconcile              # after FIC sync-invoices — matches invoices with collections
```

## API notes

- Base URL: `https://thirdparty.qonto.com/v2`
- Auth: `Authorization: {login}:{secret}` (NO base64)
- Rate limit: 1,000 req/10s, 10,000 req/10min
- Pagination: `limit` + `offset`, max 10,000 results per query
- Accounts: Main account (main) + Marketing
