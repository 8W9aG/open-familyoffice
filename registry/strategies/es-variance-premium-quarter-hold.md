# E-mini S&P 500 futures by the past quarter's variance premium

Draw `draw-1227042430`: an explore draw for a daily strategy in the futures market. This thesis was written before any test.

## The claim

US stocks earn more in the quarter after the variance risk premium is high than after it is low. The premium is the variance that options price less the variance that the index has just had. A rule that holds E-mini S&P 500 futures (`ES`) in proportion to how often the premium was high over the past quarter has a higher Sharpe ratio than `ES` held.

## The mechanism

Investors pay to insure against a jump in variance. The price of that insurance is high when they fear uncertainty more than usual, and then stocks must also offer a higher return to be held. When realised variance has caught up with the implied one, the premium is gone: the shock is here, and the holder of stocks isn't paid for it. Who loses: the investors who sell stocks while they pay a high price for protection. The rule takes the risk that they pass on.

## The sources

- **Main source:** Bollerslev, Tauchen and Zhou (2009), "Expected Stock Returns and Variance Risk Premia", *Review of Financial Studies* 22(11). It is reviewed in [`docs/literature/expected-stock-returns-variance-risk-premia.md`](../../docs/literature/expected-stock-returns-variance-risk-premia.md). Its sample ends in December 2007 (`sample_end: 2007-12-31`) and it was published in 2009. It finds that the premium predicts S&P 500 excess returns best at one quarter, with a slope of 0.47 (t = 2.86).
- The review warns that the paper has no test out of sample, and that daily closes in place of five-minute returns weaken the fit. It also says that later work reports weaker results after 2007.
- **What the project has tested:** `cboe-cndr-variance-premium`, `put-write-variance-premium` and `vwehx-variance-premium` switch once a quarter at a premium of zero, on option indices and a bond fund. None holds stocks. Issue #4025 plans a study of quarterly switches on `SPY`. This unit is a daily rule on `ES`, with holdings that overlap.

**The dependency graph.** `registry/graphs/all.json` has no edge onto `ES`, and `ES` has no research report. The thesis uses no edge.

## The exact rule

- **Ticker:** `ES`, Yahoo's continuous front month, back-adjusted by the harness.
- **Premium:** on each daily bar, the square of the VIX (FRED `VIXCLS`, the last value visible then) less the annualised variance of `ES`'s last 21 daily returns. Both are in percent squared a year.
- **High:** the premium is above 53.1. This is where the paper's fitted line for one quarter crosses zero: 2.08 / 0.47 = 4.43 a month, times 12. The number comes from the paper's sample, so the years to 2007 carry its hindsight.
- **Position:** the share of the last 63 daily bars on which the premium was high. This is the same as 63 equal parts, one opened each day and held for one quarter if the premium was high that day. The rest is in bills.
- **Rebalance:** daily. **Benchmark:** `ES` held.
- The windows (21 days for the month, 63 for the quarter) are the paper's horizons. No value was searched.

## The result expected, and what refutes it

- **Expected:** a mean share of 60% to 80%, a Sharpe ratio a little above that of `ES`, and a smaller drawdown. The share changes slowly, so costs are small.
- **Refuted** if the net Sharpe ratio is not above that of `ES` held, over the whole span or after 2007. Also refuted if the rule fails the deflated Sharpe ratio.
- **A weakness known before the test:** the share follows the premium with a delay. In a fast crash it still holds most of the book, and it can be low in the recovery.
