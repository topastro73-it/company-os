---
name: saas-business-strategy
description: "IT: Fornisce i framework operativi per governare un prodotto SaaS B2B: valutazione delle richieste di funzionalità su fit strategico, scalabilità, domanda e sforzo, matrice decisionale costruire, configurare, sviluppare su misura o rifiutare, punteggio RICE con scale, gestione della pressione commerciale e controllo dell'integrità del prodotto. Usala quando arriva una richiesta di funzionalità o quando serve dire un no motivato. EN: Provides the operating frameworks to run a B2B SaaS product: assessing feature requests on strategic fit, scalability, demand and effort, a decision matrix to build, make configurable, develop custom or decline, RICE scoring with scales, handling sales pressure and the product integrity check. Use it when a feature request comes in or when a reasoned no is needed."
ambito: prodotto-dati
---

# Skill: SaaS Business Strategy

## Purpose

Operating frameworks to run a B2B SaaS product. Product, sales and leadership agents use them when a request risks bending the product to a single customer. Write the assessments in `company/prodotto/` (requests in `richieste/`); the generic scoring methods are in the `analysis-frameworks` skill.

## Feature request assessment framework

### Criteria

1. **Strategic Fit** (High/Medium/Low): alignment with product vision and pillars
2. **Scalability** (Scalable/Partially/Custom): can it be generalised?
3. **Market Demand** (Broad/Niche/Single-customer): how many benefit?
4. **Effort vs Value**: T-shirt size against business impact

### Decision matrix

- **BUILD FOR PRODUCT**: high fit + scalable + broad demand
- **BUILD AS CONFIGURABLE**: medium-high fit + partially scalable + several customers
- **CUSTOM DEVELOPMENT**: low fit, or single customer, or unclear value
- **DECLINE/DEFER**: low fit + niche, or conflict with product integrity

## RICE Scoring

- **Reach** × **Impact** × **Confidence** / **Effort** = Score
- Impact scale: 3 = massive, 2 = high, 1 = medium, 0.5 = low, 0.25 = minimal
- Confidence: 100% = high, 80% = medium, 50% = low

## Handling sales pressure

### Red flags

- Request from a single customer with no confirmation from others
- Unrealistic timeline («we need it in two weeks»)
- Scope creep risk («just this one thing, then…»)
- Sales commission larger than the strategic value
- Matching a competitor with no real customer need

### How to respond

1. **Stay grounded**: use the framework, do not drop the process under pressure
2. **Find the real need**: the customer asks for X, but the problem is Y
3. **Propose alternatives**: there is almost always a creative solution
4. **Fast no is kind**: do not leave sales hanging if the answer is no
5. **Document everything**: set a precedent for similar requests

## Product integrity check

### Positive indicators

- Serves more customers with the same solution
- Fits the existing architecture and UX
- Strengthens the core value proposition
- Creates reusable capabilities

### Warning signs

- One-off solution that cannot be generalised
- Needs special-case code
- Adds complexity for everyone to serve one
- Conflicts with existing patterns
- Creates technical debt or a maintenance burden
