# Glossario e segmenti generici

Lessico neutro per il modello di Health Score, valido per qualsiasi tipo di azienda e di partner.
I termini dei segmenti reali (settori, taglie, canali) stanno nella config dell'istanza e in
`company/commerciale/segments.md`; qui si fissa solo come leggere gli indicatori.

## Termini usati negli indicatori

| Termine | Significato | Dove si misura |
|---------|-------------|----------------|
| Cliente | Chi paga direttamente l'azienda | CRM, fatturazione |
| Partner | Chi rivende, integra o porta clienti all'azienda | Scheda in `20-Clienti/{slug}/overview.md` |
| Utente / cliente finale | Chi usa il prodotto tramite il cliente o il partner | Piattaforma |
| Referente | Persona del cliente o del partner che parla con noi e porta avanti l'attività | CRM |
| Attività | Azione concreta fatta con il prodotto: proposta, report, campagna, login | Piattaforma, CRM |
| Utilizzo | Quanta parte degli utenti onboarded fa almeno un'attività nei 30 giorni | Piattaforma |

## Segmenti generici

Servono a scegliere il piano d'azione quando l'Health Score da solo non basta.

| Segmento | Come riconoscerlo | Attenzione particolare |
|----------|-------------------|------------------------|
| Strategico | Ricavo o influenza alti, pochi utenti ma molto visibili | Review trimestrale e QBR sempre; escalation più rapida |
| Standard | Ricavo medio, utilizzo regolare | Monitoraggio con `alert-check`, training su richiesta |
| Di volume | Molti utenti, ricavo per utente basso | Interventi di massa (webinar, guide) più che call singole |
| In onboarding | Meno di 90 giorni dal contratto | Gli indicatori di utilizzo non valgono ancora: seguire i passi di attivazione |
| In scadenza | Rinnovo entro 60 giorni | Priorità al rinnovo, indipendentemente dallo score |

## Come usarli

1. Assegna un segmento nella scheda del partner o del cliente.
2. Leggi lo score tenendo conto del segmento: un partner in onboarding con score basso non è a rischio.
3. Se due segmenti si sovrappongono, prevale il più urgente (in scadenza, poi in onboarding).
