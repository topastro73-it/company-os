# Stage, probabilità e soglie dalla config dell'istanza

Gli stage, le probabilità e le soglie di aging scritti in `SKILL.md` sono i **default** di un
funnel B2B a sei stage più `lost`. L'istanza può dichiararne di propri in un file di configurazione
della pipeline (per esempio `company/commerciale/pipeline-config.yaml`): se il file esiste, vale
quello, e `SKILL.md` serve solo come ripiego.

## Cosa può stare nella config

| Chiave | Contenuto | Default (da `SKILL.md`) |
|--------|-----------|--------------------------|
| `stages` | Mappa stage → probabilità (0–100) | discovery 20, technical-alignment 30, proposal-sent 40, negotiation 60, contract-sent 80, won 100, lost 0 |
| `aging` | Soglie in giorni: `attention`, `warning`, `critical` | 7, 14, 21 |
| `segments` | Elenco dei segmenti ammessi nel campo `segment:` | quelli di `config/company.yaml` |
| `target_weighted` | Obiettivo di valore pesato per il calcolo della copertura | nessuno |

## Regole

1. **Si legge prima la config.** Prima di calcolare probabilità o aging, cerca il file di
   configurazione della pipeline dell'istanza. Se manca, usa i default e dillo in una riga.
2. **La probabilità non si scrive a mano.** Si ricava da `stages[stage]` della config, e
   `value-weighted = round(value-gross * probability / 100)` si ricalcola a ogni cambio di stage.
3. **Le soglie di aging seguono la config.** Le fasce del §3 di `SKILL.md` si leggono così:
   - Attention: `giorni_fermo` ≥ `attention`, oppure next-step scaduto da non oltre `attention` giorni;
   - Warning: `giorni_fermo` ≥ `warning`, oppure next-step scaduto tra `attention` e `warning`, oppure `status-flag: blocked` da oltre `attention`;
   - Critical: `giorni_fermo` ≥ `critical`, oppure blocker `severity: high` aperto, oppure next-step scaduto da oltre `warning`.
4. **Uno stage sconosciuto è un errore.** Se un'opportunità ha uno stage che non è nella mappa,
   segnalalo all'owner invece di indovinare la probabilità.
5. **Il board resta una vista.** Cambiare la config non riscrive le opportunità: si rigenera il
   board e si ricalcolano i valori pesati alla prossima modifica.
