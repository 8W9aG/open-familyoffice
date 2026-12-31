# Prediction Markets and the Election

## Citation

Rajiv Sethi, [Prediction Markets and the Election](https://rajivsethi.substack.com/p/prediction-markets-and-the-election), Imperfect Information, Substack, 2 February 2025.

## Status

**used**. The election paper uses this critique to justify fixed scoring horizons and a separate trading comparison.

## Read

On 31 December 2026, a model read the public text, equations, Wisconsin tables and endnotes directly. We did not reconstruct daily positions from charts.

## Summary

Sethi argues that a predictable reversal in a convention adjustment can improve the average daily Brier score by chance.
For each model and market he starts a virtual trader with $1,000.
Each day it updates beliefs to the model forecast and chooses holdings at market prices to maximize expected log terminal wealth.

| Setting | Source finding |
| --- | --- |
| Wisconsin 2024, Silver Bulletin / FiveThirtyEight daily Brier | 0.320 / 0.339 |
| Polymarket / PredictIt daily Brier | 0.294 / 0.337 |
| PredictIt return, Silver / FiveThirtyEight | −4.28% / 0.57% |
| Polymarket return, Silver / FiveThirtyEight | 1.42% / 4.42% |

## Where the claims go beyond the evidence

**One outcome.** A constant half gives 0.25 here. Repeated forecasts share the same result.
Sethi cautions that late price changes helped Wisconsin trades. Profit also depends on liquidity, fees and the chosen market.
The [earlier paper](https://dspace.mit.edu/entities/publication/1fd208f2-0b8b-4469-89aa-fb5f8c249fa3) covers earlier elections. We could not check the announced full 2024 extension.

## Use in this repo

**Keep both measures.** `papers/election-forecasts-against-markets/README.md` cites this example and scores each race at three fixed times (#4622).
It makes the one-day Brier difference primary and reports trading separately.
Keep `open_familyoffice/evaluation/stats/scoring.py` independent of execution. Show a fee-adjusted replay beside it, stating when quotes were available and how positions changed.
