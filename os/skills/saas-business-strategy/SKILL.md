---
name: saas-business-strategy
description: "IT: Fornisce i framework operativi per governare un prodotto SaaS B2B: valutazione delle richieste di funzionalità su fit strategico, scalabilità, domanda e sforzo, matrice decisionale costruire, configurare, sviluppare su misura o rifiutare, punteggio RICE con scale, gestione della pressione commerciale e controllo dell'integrità del prodotto. Usala quando arriva una richiesta di funzionalità o quando serve dire un no motivato. EN: Provides the operating frameworks to run a B2B SaaS product: assessing feature requests on strategic fit, scalability, demand and effort, a decision matrix to build, make configurable, develop custom or decline, RICE scoring with scales, handling sales pressure and the product integrity check. Use it when a feature request comes in or when a reasoned no is needed."
ambito: prodotto-dati
---

# Skill: SaaS Business Strategy

## Scopo

Framework operativi per gestire un prodotto SaaS B2B. Li usano gli agenti di prodotto, vendite e direzione quando una richiesta rischia di piegare il prodotto a un solo cliente. Le valutazioni vanno scritte in `company/prodotto/` (richieste in `richieste/`); i metodi generici di punteggio sono nella skill `analysis-frameworks`.

## Framework di valutazione di una richiesta di funzionalità

### Criteri

1. **Strategic Fit** (High/Medium/Low): allineamento con visione e pilastri del prodotto
2. **Scalability** (Scalable/Partially/Custom): è generalizzabile?
3. **Market Demand** (Broad/Niche/Single-customer): quanti ne beneficiano?
4. **Effort vs Value**: taglia (T-shirt size) contro impatto sul business

### Matrice decisionale

- **BUILD FOR PRODUCT**: fit alto + scalabile + domanda ampia
- **BUILD AS CONFIGURABLE**: fit medio-alto + parzialmente scalabile + più clienti
- **CUSTOM DEVELOPMENT**: fit basso, oppure cliente singolo, oppure valore poco chiaro
- **DECLINE/DEFER**: fit basso + nicchia, oppure conflitto con l'integrità del prodotto

## RICE Scoring

- **Reach** × **Impact** × **Confidence** / **Effort** = Score
- Scala di Impact: 3 = massivo, 2 = alto, 1 = medio, 0.5 = basso, 0.25 = minimo
- Confidence: 100% = alta, 80% = media, 50% = bassa

## Gestione della pressione commerciale

### Segnali d'allarme

- Richiesta di un solo cliente senza conferma da altri
- Tempi irrealistici («ci serve in due settimane»)
- Rischio di scope creep («solo questa cosa, poi…»)
- Commissione di vendita maggiore del valore strategico
- Allineamento a un concorrente senza un bisogno reale del cliente

### Come rispondere

1. **Stay grounded**: usa il framework, non abbandonare il processo sotto pressione
2. **Find the real need**: il cliente chiede X, ma il problema è Y
3. **Propose alternatives**: quasi sempre esiste una soluzione creativa
4. **Fast no is kind**: non tenere in sospeso chi vende se la risposta è no
5. **Document everything**: crea un precedente per richieste simili

## Controllo dell'integrità del prodotto

### Indicatori positivi

- Serve più clienti con la stessa soluzione
- Si inserisce nell'architettura e nella UX esistenti
- Rafforza la proposta di valore centrale
- Crea capacità riutilizzabili

### Segnali di rischio

- Soluzione una tantum non generalizzabile
- Richiede codice per un caso speciale
- Aggiunge complessità per tutti per servirne uno
- È in conflitto con i pattern esistenti
- Crea debito tecnico o costi di manutenzione
