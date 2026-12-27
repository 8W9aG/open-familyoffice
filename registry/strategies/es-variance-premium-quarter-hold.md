# E-mini S&P 500 futures by the past quarter's variance premium

Draw `draw-1227042430`: an explore draw for a daily strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** US stocks earn more in the quarter after options price much more variance than the index has just had.
- **Rule:** Each day, hold ES at the share of the past 63 days on which that premium was high, else bills.
- **Result:** Sharpe +0.48 against ES's +0.44 from 2001 to 2026, with a drawdown of 35% against 57%; candidate.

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

## The result

The test: `uv run python scripts/backtest.py es-variance-premium-quarter-hold`, one trial, on daily bars from 2001-01-19 to 2026-12-23 (6,547 periods). The figures are net of costs and before UK tax.

| | The rule | `ES` held |
| --- | ---: | ---: |
| Return a year | +7.1% | +8.1% |
| Volatility | 13.4% | 19.0% |
| Sharpe ratio | +0.48 | +0.44 |
| Largest loss | −34.7% | −57.2% |

**Verdict: candidate.** It passes the deflated Sharpe ratio (0.992 against 0.95, over one trial) and the drawdown cap. It fails StepM. It also fails the test against its benchmark after costs and tax: its monthly Sharpe ratio is only 0.007 above that of `ES` (p = 0.38).

**Did the thesis hold?** By the letter of the refutation rule, yes: the Sharpe ratio is above that of `ES` over the whole span and after 2007, and the rule passes the deflated Sharpe ratio. But the evidence doesn't support the mechanism, for two reasons:

1. **The timing is no better than chance.** The harness compares the rule with random timing at the same exposure. The rule is at the 54th percentile (p = 0.46). The mean share was 76%, and a long position in stocks at that share explains the return and most of the smaller drawdown.
2. **The premium barely sorts the quarters.** In a check outside the harness, `ES` earned 2.2% over bills in the 63 days after a high premium, and 1.6% after a low one. The gap has t = 0.54, with errors that allow for the overlap. From 2008 the two are 3.0% and 2.5% (t = 0.39). The premium was high on 77% of days. This check is not a trial and is not in the ledger.

So the deflated Sharpe ratio here mostly measures the premium for holding stocks.

**After the source.** To the end of 2007 the rule's Sharpe ratio was +0.26 against +0.16. After it, over 4,776 periods, it was +0.76 against +0.67. The Sharpe ratio stayed above that of `ES`, but the mean excess was −0.011% a day, because the rule held less in a rising market. The harness's check after the source reads that mean, so it fails.

**The falls and the recoveries.** The rule held a mean share of 59% from October 2007 to March 2009, and lost 32% against 57%. The weakness that the thesis named showed in 2020. In the crash from 19 February to 23 March the share was still 79%, and the rule lost 22% against 28%. In the rest of the year it gained 43% against 76%.

**A check of the signal.** The share was built again outside the harness from the VIX and the benchmark's returns. It differs from the harness's exposure by a mean of 0.008. The best match reads the VIX one or two days late, as FRED's release time and the fill at the next close require.

## What it did without

- **Realised variance from five-minute returns.** The paper uses them. The rule reads 21 daily closes, and the review says that this weakens the quarterly fit.
- **A quoted spread for `ES`.** The harness estimates the spread from daily ranges, which overstates it for futures (#1659). Costs took 17% of the Sharpe ratio before costs, so a true spread would help the rule a little. It would not change the timing result.
- **Years before 2001.** The paper's sample starts in 1990, and `ES` starts in 2000 on Yahoo. So only seven of its 18 years are in the first part of the split.

## Literature

The main source has its review in `docs/literature/`, so no literature issue was opened. Issue #4025 still stands: it asks the same question of `SPY` from 1993, with quarterly switches. This result lowers the prior for it.
