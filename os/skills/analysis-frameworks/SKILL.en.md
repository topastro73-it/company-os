---
name: analysis-frameworks
description: "IT: Raccoglie i framework analitici di base usati dagli agenti per decidere e dare priorità: punteggio RICE, analisi SWOT, matrice valore/sforzo, i cinque perché per la causa radice e matrice decisionale con criteri pesati. Ogni framework ha la formula o la griglia pronta e il momento giusto per usarlo. Usala quando devi ordinare iniziative, confrontare opzioni o capire perché qualcosa è andato storto. EN: Collects the basic analytical frameworks agents use to decide and prioritise: RICE scoring, SWOT analysis, the value and effort matrix, the five whys for root cause and a decision matrix with weighted criteria. Each framework comes with its ready formula or grid and the right moment to use it. Use it when you must rank initiatives, compare options or understand why something went wrong."
ambito: prodotto-dati
---

# Skill: Analysis Frameworks

## Purpose

Give all agents the same analytical frameworks, so priorities and decisions read the same way in every zone. Write the result of an analysis in the relevant zone (for example `company/prodotto/` for product priorities, `company/direzione/` for strategic choices) with the method used stated at the top.

## Which framework when

| Situation | Framework |
|---|---|
| Rank a list of initiatives or requests | RICE, then the value/effort matrix as a summary |
| Assess a strategic move or a market | SWOT |
| A problem keeps coming back and the reason is unclear | 5 Whys |
| Several options to compare on different criteria | Decision matrix |

## RICE Scoring

`Reach × Impact × Confidence / Effort = Score`

Compute it for each initiative with the same units, then sort by score. The score drives the discussion, it does not replace it: if the result contradicts common sense, revisit the estimates. The Impact and Confidence scales for product work are in the `saas-business-strategy` skill.

## SWOT

Strengths, Weaknesses, Opportunities, Threats. Strengths and weaknesses are internal, opportunities and threats are external. For each item, state the fact that supports it; an item without a fact is an opinion and must be marked as such.

## Value/Effort Matrix

2×2 grid:

| | Low effort | High effort |
|---|---|---|
| **High value** | Quick Wins | Strategic Bets |
| **Low value** | Fill-ins | Avoid |

Start with the Quick Wins, plan the Strategic Bets, fill gaps with Fill-ins, avoid the bottom-right items.

## 5 Whys

For root cause analysis: ask «why?» five times in a row, starting from the symptom, until you reach a cause you can act on. Each answer must be a verified fact, not a guess. If the chain splits, follow every branch.

## Decision Matrix

With several options, score each on weighted criteria and pick the highest score. Always include impact, effort, risk and strategic alignment. Write the weights before scoring, so they are not tuned to the result you want. If the decision matters, record it with the `os/protocols/decisions.md` protocol.
