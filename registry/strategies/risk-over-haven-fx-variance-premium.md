# Risk currencies over haven currencies after a high variance premium

Draw `draw-1227054615`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** risk currencies beat havens in the quarter after stock options price much more variance than the index has just had.
- **Rule:** Each quarter, hold the Australian and Canadian dollars against the yen and the franc if that premium is high, else bills.
- **Result:** Sharpe +0.06 against the four pairs' +0.17 from 1997 to 2026, with a drawdown of 20% against 26%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py risk-over-haven-fx-variance-premium`, one trial, on daily bars from 1997-01-02 to 2026-12-25 (7,800 periods). The figures are net of costs and before UK tax.

| | The rule | The four pairs held |
| --- | ---: | ---: |
| Return a year | +2.5% | +3.3% |
| Volatility | 6.0% | 7.4% |
| Sharpe ratio | +0.06 | +0.18 |
| Largest loss | −20.1% | −26.5% |

**Verdict: rejected.** It fails the deflated Sharpe ratio (0.63 against 0.95, over one trial), StepM, and the test against its benchmark after costs and tax (p = 0.83). It passes the drawdown cap.

**Did the thesis hold?** No. It is refuted on each count that it named:

- **The benchmark wins.** The Sharpe ratio is below that of the four pairs held, over the whole span and after 2007.
- **The timing is worse than most random timing.** The rule is at the 15th percentile of random timing at the same exposure (p = 0.85). It was in the market on 75% of days, as expected.

**After the source.** From 2008 the harness's split gives the rule a Sharpe ratio of +0.30 against +0.45, with a mean excess of −0.004% a day. The split's ratios don't take off the bill rate, so they are higher than those in the table.

## What the quarters show

These checks were made after the test, outside the harness. They are not trials, and they are not in the ledger.

**The full book exists only from 2006.** The backtest starts in 1997 with `USDJPY` alone. Yahoo's `CADUSD` and `USDCHF` start in September 2003, and `AUDUSD` in May 2006. Before then the dollar doesn't cancel, so the early years don't test the thesis. From July 2006, with all four pairs, the rule did worse: a Sharpe ratio of −0.03 against +0.23.

**The sign is the wrong way round.** From July 2006, the four pairs lost 0.07% over bills in the mean quarter after a high premium (59 quarters). They earned 1.30% after a low one (23 quarters). The gap has t = −2.42. Without the fourth quarter of 2008, it has t = −2.20. A likely reason is that a low premium follows a shock, when the risk currencies have already fallen and then recover: the second quarter of 2020 (+3.9%) is one. But this split was found after the test, on 23 quarters. It is a reason for doubt about the thesis, not evidence for the opposite rule. A unit that reverses the sign would carry this hindsight, and would belong to this family.

**The signal turns on single days in a crisis.** At the start of October 2008 the rule read a high premium and held through a loss of 11.1%. The VIX and `SPY`'s variance move so fast then that a read one day earlier or later gives a low premium. A separate rebuild of the premium from `SPY` and the VIX agrees with the rule's position in all 119 quarters, for a delay of zero to two days.

## What it did without

- **A full book before 2006.** See above. The Federal Reserve's H.10 rates would give all four pairs from 1990. They are under `wanted`.
- **The yen's carry in the early years.** `USDJPY` earned no carry in 1,019 of its 5,853 held periods, because the harness knew no rate yet.
- **Realised variance from five-minute returns.** The paper uses them. The rule reads 21 daily closes, and the review says that this weakens the quarterly fit.
- **Currency options.** The premium is that of US stocks. A premium for each currency would be closer to the mechanism.

## Literature

Both sources have their review in `docs/literature/`, so no literature issue was opened.
