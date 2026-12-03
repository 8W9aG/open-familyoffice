# Gold's real price against its trailing mean, as first written

A revision of `gold-real-value` (draw `draw-1201222437`, #1073), not a new draw. The maintainer asked for it on 2026-12-01, once #1074 let the grammar say the rule.

## In brief

- **Claim:** Gold's real price reverts to its mean, tested as first written.
- **Rule:** Each quarter, hold GLD when the z-score of its price over US CPI, on a 1,260-day window, is below zero, else bills.
- **Result:** Sharpe +0.27 against GLD's +0.38 from 2010 to 2026, with a drawdown of 27% against 46%, under decision rule version 6 (#1562); rejected.

## The thesis

The thesis is `gold-real-value`'s, unchanged and written before either test: gold's real price reverts to its mean (Erb and Harvey 2013, *Financial Analysts Journal* 69(4), 10–42), so hold GLD at the start of each quarter when its price deflated by US CPI is below its trailing 5-year mean, and hold bills otherwise. Its mechanism, sources and the result it expects and that refutes it are in `gold-real-value.md`.

`gold-real-value`'s first run of this rule held nothing, because the interpreter read the daily price and the monthly CPI on different offsets. Its test then used a weaker form, a 5-year change in real terms, and was a candidate whose thesis did not hold (Sharpe ratio 0.44 against GLD's 0.59). That result stays published. This unit tests the rule as first written, now that #1074 reads the CPI on GLD's bars as known at each bar.

## The exact rule

- Ticker: `GLD`. Deflator: FRED's `CPIAUCSL`, read on GLD's bars from its first release.
- Horizon: quarterly.
- Signal: `zscore(ratio(price, series(fred.CPIAUCSL)), window) < $zero`, with `window: 1260` daily bars and `zero: 0`.
- Sizing: GLD's whole book when the signal holds, else bills. Benchmark: GLD bought and held.

## The result expected, and what refutes it

As in `gold-real-value.md`: expected a lower return than GLD but a similar or higher Sharpe ratio and a smaller drawdown. Refuted if its Sharpe ratio is below GLD's, its mean excess over GLD after costs and tax is at or below zero, or its deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py gold-real-value-zscore`, on Yahoo's GLD from 2004-11-19 to 2026-12-01 (5,542 periods), with CPI on GLD's bars from its first release, idle cash at the three-month bill rate, and UK tax. The 1,260-bar window leaves the book in bills until late 2009.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/gold-real-value-zscore.json`) has a DSR of 0.832, against 0.962 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.92, under the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over GLD after costs and tax is −0.000347 a period.

| Metric | Strategy, net | GLD bought and held |
| --- | --- | --- |
| Total | +51.1% | +644.9% |
| A year | +1.9% | +9.5% |
| Volatility | 7.1% | 18.3% |
| Sharpe ratio | +0.30 | +0.59 |
| Max drawdown | −26.5% | −45.6% |

Mean gross exposure was 27.2%. Costs were 0.4% of capital, 1% of the Sharpe ratio before costs.

**The thesis did not hold**, again. The rule as first written did worse than `gold-real-value`'s weaker form (Sharpe ratio 0.30 against 0.44), and both are under GLD's 0.59. Gold's real price was above its 5-year mean through most of the sample, so the rule held gold about a quarter of the time and missed its rises. Two tests of the golden constant over 5 years, one per form, both fail.

## What it did without

- **A long history.** The paper's average is over a century, and its horizon is 10 years. GLD starts in 2004, so the window is 5 years.
- **The paper.** Only its abstract and summaries were read. #1075 holds the review.
