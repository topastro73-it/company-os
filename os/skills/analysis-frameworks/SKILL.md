---
name: analysis-frameworks
description: "IT: Raccoglie i framework analitici di base usati dagli agenti per decidere e dare priorità: punteggio RICE, analisi SWOT, matrice valore/sforzo, i cinque perché per la causa radice e matrice decisionale con criteri pesati. Ogni framework ha la formula o la griglia pronta e il momento giusto per usarlo. Usala quando devi ordinare iniziative, confrontare opzioni o capire perché qualcosa è andato storto. EN: Collects the basic analytical frameworks agents use to decide and prioritise: RICE scoring, SWOT analysis, the value and effort matrix, the five whys for root cause and a decision matrix with weighted criteria. Each framework comes with its ready formula or grid and the right moment to use it. Use it when you must rank initiatives, compare options or understand why something went wrong."
ambito: prodotto-dati
---

# Skill: Analysis Frameworks

## Scopo

Dare a tutti gli agenti gli stessi framework analitici, così che priorità e decisioni si leggano allo stesso modo in ogni zona. Il risultato di un'analisi va scritto nella zona pertinente (per esempio `company/prodotto/` per priorità di prodotto, `company/direzione/` per scelte strategiche) con il metodo usato dichiarato in testa.

## Quando usare quale framework

| Situazione | Framework |
|---|---|
| Ordinare un elenco di iniziative o richieste | RICE, poi matrice valore/sforzo per sintesi |
| Valutare una mossa strategica o un mercato | SWOT |
| Un problema si ripete e non si capisce perché | 5 Whys |
| Più opzioni da confrontare con criteri diversi | Matrice decisionale |

## RICE Scoring

`Reach × Impact × Confidence / Effort = Score`

Si calcola per ogni iniziativa con le stesse unità, poi si ordina per punteggio. Il punteggio guida la discussione, non la sostituisce: se il risultato contraddice il buon senso, rivedi le stime. La scala di Impact e Confidence per il prodotto è nella skill `saas-business-strategy`.

## SWOT

Strengths, Weaknesses, Opportunities, Threats. Punti di forza e debolezza sono interni, opportunità e minacce sono esterne. Per ogni voce indica il fatto che la sostiene; una voce senza fatto è un'opinione e va segnata come tale.

## Value/Effort Matrix

Griglia 2×2:

| | Sforzo basso | Sforzo alto |
|---|---|---|
| **Valore alto** | Quick Wins | Strategic Bets |
| **Valore basso** | Fill-ins | Avoid |

Si parte dai Quick Wins, si pianificano gli Strategic Bets, si riempiono i vuoti con i Fill-ins, si evitano le voci in basso a destra.

## 5 Whys

Per l'analisi della causa radice: chiedi «perché?» cinque volte di seguito, partendo dal sintomo, fino a una causa su cui si può agire. Ogni risposta deve essere un fatto verificato, non un'ipotesi. Se la catena si divide, segui ogni ramo.

## Decision Matrix

Con più opzioni, valuta ciascuna su criteri pesati e scegli il punteggio più alto. Includi sempre impatto, sforzo, rischio e allineamento strategico. Scrivi i pesi prima di dare i voti, per non aggiustarli sul risultato che si vuole. Se la decisione è importante, registrala con il protocollo `os/protocols/decisions.md`.
