# Risk currencies over haven currencies after a high variance premium

Draw `draw-1227054615`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

The Australian and Canadian dollars earn more against the yen and the Swiss franc in the quarter after options price much more stock variance than the index has just had. A rule that holds the risk currencies against the havens only in those quarters has a higher Sharpe ratio than the same four positions held all the time.

## The mechanism

The variance risk premium is the variance that S&P 500 options price less the variance that the index has just had. It is high when investors pay a lot to insure against a shock. They then also want a higher return to hold any asset that falls in a shock. The Australian and Canadian dollars are such assets, and the yen and the franc are the opposite: they rise when investors flee. So the risk currencies should be cheap against the havens when the premium is high, and earn more over the next quarter. When realised variance has caught up with the implied one, the shock is here and the holder isn't paid for it. Who loses: investors who buy yen and francs as insurance when insurance costs the most.

## The sources

- **Main source:** Bollerslev, Tauchen and Zhou (2009), "Expected Stock Returns and Variance Risk Premia", *Review of Financial Studies* 22(11), reviewed in [`docs/literature/expected-stock-returns-variance-risk-premia.md`](../../docs/literature/expected-stock-returns-variance-risk-premia.md). Its sample ends in December 2007 (`sample_end: 2007-12-31`) and it was published in 2009. It finds that the premium predicts S&P 500 excess returns best at one quarter, with a slope of 0.47 (t = 2.86). It tests stocks only. The step to currencies is this thesis's own.
- **Why these currencies:** Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in [`docs/literature/carry-fx-volatility.md`](../../docs/literature/carry-fx-volatility.md), find that high-interest currencies lose when FX volatility jumps, and low-interest ones gain. In our ticker reports the daily correlation with `SPY` is 0.57 for `AUDUSD` and 0.47 for `CADUSD`. These two figures read data to December 2026, so the choice of the risk currencies carries some hindsight.
- **What the project has tested:** no FX unit reads the variance premium. `aud-calm-filter`, `yen-calm-filter` and `cad-out-in-turbulent` read the level of the VIX or a market condition, daily, and were rejected. `es-variance-premium-quarter-hold` uses the same premium and threshold on `ES`. It is a candidate, but its timing was no better than chance. That lowers the prior for this unit.

**The dependency graph.** The latest build has no usable edge into `AUDUSD`, `CADUSD` or `USDCHF` (section 4 of their reports), and `registry/graphs/suggested-edges.json` has none into any of the four pairs. The thesis uses no edge.

## The exact rule

- **Tickers:** `AUDUSD`, `CADUSD`, `USDJPY` and `USDCHF`, each long at a quarter of the book. The US dollar cancels: the book is long the Australian and Canadian dollars, and short the yen and the franc.
- **Premium:** the square of the VIX (FRED `VIXCLS`, the last value visible then) less the annualised variance of `SPY`'s last 21 daily returns. Both are in percent squared a year.
- **Condition:** at the start of each quarter, hold the four pairs if the premium is above 53.1. Hold three-month Treasury bills otherwise. The number is where the paper's fitted line for one quarter crosses zero: 2.08 / 0.47 = 4.43 a month, times 12. It comes from the paper's sample, so the years to 2007 carry its hindsight.
- **Benchmark:** the four pairs bought and held.
- The windows are the paper's: one month of realised variance and one quarter of holding. No value was searched.

## The result expected, and what refutes it

- **Expected:** in the market in 60% to 80% of quarters, a Sharpe ratio of 0.1 to 0.4, and a smaller drawdown than the four pairs held.
- **Refuted** if the net Sharpe ratio is not above that of the four pairs held, over the whole span or after 2007. Also refuted if the rule fails the deflated Sharpe ratio, or if its timing is no better than random timing at the same exposure.
- **Weaknesses known before the test:** there are only about 90 quarters, and one switch a quarter can't leave during a crash that starts mid-quarter.
