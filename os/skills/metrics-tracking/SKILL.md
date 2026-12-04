---
name: metrics-tracking
description: "IT: Governa le fonti dei dati, la cadenza di aggiornamento e i comandi per tenere fresche le metriche aziendali: ricavi ricorrenti, clienti attivi, churn, pipeline, CAC, NPS, burn rate, runway e salute dei partner. Offre i comandi update-metrics, partner-metrics, dashboard e freshness-check, e non inventa mai un dato: lo chiede alla persona. Usala per aggiornare i KPI o controllare quali sono scaduti. EN: Governs data sources, update cadence and commands to keep company metrics fresh: recurring revenue, active customers, churn, pipeline, CAC, NPS, burn rate, runway and partner health. It offers the update-metrics, partner-metrics, dashboard and freshness-check commands, and never invents a figure: it asks the person. Use it to update KPIs or to check which ones are out of date."
ambito: prodotto-dati
---

# Skill: Metrics Tracking

## Scopo

Gestione delle fonti dati, della cadenza di aggiornamento e dei comandi interattivi per mantenere le metriche sempre fresche. La usano gli agenti di direzione, finanza, prodotto e Chief of Staff (`cos`).

I KPI vivono in `company/direzione/metrics/kpis.md`. La zona `direzione` ha il master su Drive: `company/direzione/` è uno snapshot. In sessione admin un file modificato lì va ripubblicato (`osctl publish`), altrimenti il prossimo snapshot lo sovrascrive. I dati finanziari 🔴 (importi di bilancio, compensi) restano in `vault/` e non entrano nel file dei KPI.

## Mappa delle fonti dati

I nomi degli strumenti sono quelli configurati per la tua azienda (`config/integrations.yaml`); la colonna Owner usa i ruoli degli agenti.

| Metrica | Fonte primaria | Fonte secondaria | Cadenza | Owner |
|---------|---------------|-----------------|---------|-------|
| **MRR / ARR** | Pagamenti / fatturazione | Foglio di finanza | Mensile (entro il 5) | finanza |
| **Clienti attivi** | Piattaforma (tenant attivi) | CRM | Settimanale | prodotto |
| **Utenti/clienti onboarded** (per partner) | Piattaforma | Report del partner | Settimanale | prodotto |
| **Utenti/clienti attivi** (30 gg) | Piattaforma (accessi/attività) | — | Settimanale | prodotto |
| **Churn rate** | Piattaforma + CRM | — | Mensile | vendite |
| **Pipeline value** | CRM | Tracker vendite | Settimanale | vendite |
| **Win rate** | CRM | — | Mensile | vendite |
| **Sales cycle** | CRM | — | Mensile | vendite |
| **CAC** | Spesa marketing / nuovi clienti | — | Mensile | finanza + marketing |
| **NPS** | Strumento di sondaggio | Feedback qualitativo | Trimestrale | prodotto |
| **WAU** | Analytics della piattaforma | — | Settimanale | prodotto |
| **Burn rate** | Conto corrente / contabilità | — | Mensile (entro il 10) | finanza |
| **Runway** | Burn rate + cassa | — | Mensile | finanza |
| **LTV/CAC** | Calcolato (LTV = ACV / churn) | — | Trimestrale | finanza |
| **Partner health score** | Skill `customer-success` | — | Settimanale | vendite / cos |
| **Feature adoption** | Analytics della piattaforma | — | Mensile | prodotto |
| **Uptime** | Monitoraggio | — | Continuo | cto |

## Cadenza di aggiornamento

### Settimanale (ogni lunedì)
- Clienti attivi
- Utenti/clienti onboarded e attivi (per partner)
- Pipeline value
- WAU
- Partner health score (rapido)

### Mensile (entro il 10 del mese)
- MRR / ARR
- Churn rate
- Win rate, sales cycle
- CAC
- Burn rate, runway
- Feature adoption

### Trimestrale
- Sondaggio NPS
- Rapporto LTV/CAC
- Dati dei QBR con i partner
- Benchmark competitivo

## Comandi

| Comando | Descrizione | Output |
|---------|------------|--------|
| `update-metrics` | Guida interattiva per aggiornare le metriche | Aggiorna `company/direzione/metrics/kpis.md` |
| `partner-metrics` | Aggiorna le metriche di un partner | Aggiorna la scheda del partner |
| `dashboard` | Genera lo snapshot delle metriche correnti | Report sintetico |
| `freshness-check` | Verifica quali metriche sono scadute | Elenco da aggiornare |

## Comando: update-metrics

### Processo (interattivo)
1. Esegui `freshness-check` per trovare le metriche scadute
2. Per ogni metrica scaduta chiedi il valore aggiornato:
   ```
   Le seguenti metriche necessitano aggiornamento:

   1. MRR (ultimo: {data}) — Qual è l'MRR attuale?
   2. Churn rate (ultimo: {data}) — Qual è il churn del mese?
   3. Pipeline value (ultimo: {data}) — Valore attuale della pipeline?

   Rispondi con i numeri o "skip" per saltare.
   ```
3. Aggiorna `company/direzione/metrics/kpis.md` con i nuovi valori
4. Aggiorna il timestamp `last-updated` di ogni metrica modificata

### Regole
- Non inventare dati: chiedi SEMPRE alla persona
- Se un dato manca, segnalalo come «non disponibile» e indica la fonte
- Registra la data di aggiornamento di ogni metrica

## Comando: partner-metrics

### Input
- Slug del partner

### Processo
1. Leggi la scheda del partner in `company/clienti/{slug}/overview.md`
2. Chiedi le metriche aggiornate:
   - Utenti/clienti onboarded
   - Utenti/clienti attivi (30 gg)
   - Ricavo generato dal partner
   - Numero di proposte inviate nel mese
   - Feedback/NPS
3. Aggiorna la scheda
4. Ricalcola l'health score (skill `customer-success`)

## Comando: dashboard

### Formato dell'output
```
## Metrics Dashboard — {data}

### Revenue
| Metrica | Valore | vs mese prec. | vs target | Freshness |
|---------|--------|---------------|-----------|-----------|
| MRR | {valore} | {+X%} | {X% del target} | Aggiornato il {data} |
| ARR | {valore} | — | — | Calcolato |

### Growth
| Metrica | Valore | Trend | Freshness |
|---------|--------|-------|-----------|
| Partner attivi | {N} | {+N} | {data} |
| Clienti/utenti totali | {N} | {+N} | {data} |

### Sales
| Metrica | Valore | Trend | Freshness |
|---------|--------|-------|-----------|
| Pipeline | {valore} | — | {data} |
| Win rate | {X%} | — | {data} |

### Health
| Partner | Score | Trend |
|---------|-------|-------|
| {Partner A} | {score} | ↑ |
| {Partner B} | {score} | ↓ |

Dati scaduti: {elenco delle metriche oltre la soglia}
```

## Comando: freshness-check

### Processo
1. Leggi `company/direzione/metrics/kpis.md` e controlla la data dell'ultimo aggiornamento di ogni metrica
2. Leggi le schede in `company/clienti/*/overview.md` e controlla `last-metrics-update`
3. Confronta con la cadenza attesa (mappa delle fonti qui sopra)
4. Genera il report

### Formato dell'output
```
## Metrics Freshness Check — {data}

### Metriche SCADUTE
| Metrica | Ultimo aggiornamento | Cadenza | Scaduta da | Owner |
|---------|---------------------|---------|-----------|-------|
| {metrica} | {data} | {cadenza} | {N giorni} | {owner} |

### Metriche OK
| Metrica | Ultimo aggiornamento | Prossimo aggiornamento |
|---------|---------------------|----------------------|
| {metrica} | {data} | {data} |

### Partner senza metriche aggiornate
| Partner | Ultimo aggiornamento | Scaduto da |
|---------|---------------------|-----------|
| {slug} | {data} | {N giorni} |

Suggerimento: esegui `update-metrics` per aggiornare le metriche scadute.
```

## Integrazione con il ritmo operativo

Il ritmo è descritto nella skill `operating-rhythm`.

- **Giornaliero**: `freshness-check` automatico; le metriche critiche scadute (MRR, burn rate, runway) entrano nel controllo giornaliero
- **Settimanale**: sintesi della freshness di tutte le metriche e promemoria per quelle settimanali non aggiornate
- **Mensile**: report di freshness completo e avviso sulle metriche trimestrali in scadenza

## Dove vivono i dati

| Dato | Percorso |
|------|----------|
| Dashboard KPI | `company/direzione/metrics/kpis.md` |
| Schede partner (metriche) | `company/clienti/{slug}/overview.md` |
| Report sulle metriche | `company/direzione/reports/metrics-*.md` |
| Segmenti clienti | `company/commerciale/segments.md` |
