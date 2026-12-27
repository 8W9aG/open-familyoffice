# A 30-delta covered call on the S&P 500, scaled by the inverse of its variance

Draw `draw-1227120423`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Cutting a covered call when its variance is high earns more for each unit of risk than holding it.
- **Rule:** Each month, hold `CBOE-BXMD` at min(1, 0.10² / σ²) on its last 21 daily returns, with bills for the rest.
- **Result:** Sharpe +0.62 against CBOE-BXMD's +0.57 from 1986 to 2026, with a drawdown of 17% against 47%; candidate.

## The claim

At the start of each month, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold against it each month) at min(1, 0.10² / σ²). Here σ² is the annualised variance of its last 21 daily returns. Hold three-month Treasury bills with the rest. This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held, with a smaller maximum drawdown.

`put-write-variance-managed` tested the same scale on `CBOE-PUT`, each week, from 2007. Its Sharpe ratio was higher in daily returns and slightly lower in monthly returns, and its gain came from two crashes that were known before the test. Its write-up names the missing years before 2007 as its main gap. `CBOE-BXMD` starts in 1986. So this unit is a replication on about 20 years that the first unit could not see, with both parameters kept.

## The mechanism

- **What the holder is paid for.** Israelov and Nielsen (2015) split a covered call into passive equity, short volatility and equity timing. The first two are paid. The timing comes from the call's changing delta, and it adds risk with no return.
- **The position grows riskier after a fall.** When the index falls, the sold call loses its delta, so the holder is left with almost all of the stock's risk until the next roll. The index itself also moves more then. The premium already received doesn't change.
- **Variance persists and pay may not follow.** Moreira and Muir (2017) find that last month's variance predicts this month's variance well, and barely predicts the return. If that holds here, a holder who cuts the position after a turbulent month gives up little return for much less risk.
- **Who loses.** The holder who sells calls for income at a fixed size through turbulence.

Against it: Cederburg, O'Doherty, Wang and Yan (2020) find that scaling alone raises the Sharpe ratio of about half of 103 strategies, and that the market's gain is mostly from the Great Depression, which is not in this sample. New calls also carry their richest premium just after a crash. A monthly rule also acts late: a crash inside a month, such as October 1987, meets the position at the size set before it.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance* 72(4). Its review is `docs/literature/volatility-managed-portfolios.md`. The sample ends in 2015. It scales factors each month by the inverse of the last month's variance, which is this rule's frequency. It doesn't scale a covered call.
- Cederburg, S., O'Doherty, M., Wang, F. and Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1). Its review is `docs/literature/volatility-managed-portfolios-reply.md`. It is the main evidence against the thesis.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Its review is `docs/literature/covered-calls-uncovered.md`.

**Hindsight.** This is not a blind test. I read the result of `put-write-variance-managed`, and the full-period returns, volatility (about 15%) and drawdown (47%) of `CBOE-BXMD` in other units. I know when the crashes of 1987, 2000 to 2002, 2008 and 2020 came. I have not computed the return of this rule, or of any variance scale on `CBOE-BXMD`.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` names no `CBOE-` ticker. The thesis uses no edge.

## The exact rule

- Ticker: `CBOE-BXMD`. Benchmark: `CBOE-BXMD` bought and held.
- Rebalance: monthly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Share: min(1, 0.01 / σ²), with σ² the annualised variance of the last 21 daily returns of `CBOE-BXMD`. The rest is in three-month Treasury bills. The book never levers up.
- Parameters: `window: 21` and `target: 0.01`, both as in `put-write-variance-managed`. They are not tuned to this ticker, and this draw will try no other value.

## The result expected, and what refutes it

Expected: a lower return than `CBOE-BXMD`, because the rule holds bills part of the time and never levers up, with a much smaller volatility and drawdown. The check on the excess over the benchmark will probably fail.

Refuted if any of these is true:

- The net Sharpe ratio over bills is at or below that of `CBOE-BXMD` held.
- The maximum drawdown is not smaller than that of `CBOE-BXMD` held.
- In the span before 2007-02-06, which the first unit could not see, the Sharpe ratio over bills is at or below that of `CBOE-BXMD` on the same days. Then the replication fails.

One more comparison tests whether the timing matters. A constant share of `CBOE-BXMD` with the rule's volatility has the Sharpe ratio of `CBOE-BXMD`, and a drawdown of its own. The rule's drawdown should be below that one too.

## The test

`uv run python scripts/backtest.py covered-call-variance-managed`, on 2026-12-27. It ran once, on daily bars from 1986-08-04 to 2026-12-24 (10,172 periods). No parameter changed after the thesis. The harness counts one trial. That is too few, because the rule and its parameters came from an earlier unit whose result I had read.

## The result

**Verdict: `candidate`.** The deflated Sharpe ratio is 1.000 against the level of 0.95, and StepM rejects a zero alpha at a family-wise error of 10%. Both test the return against bills. The check against the benchmark fails: after costs and UK tax, the rule's monthly Sharpe ratio over bills is 0.034 below that of `CBOE-BXMD` held (one-sided p = 0.83).

From the harness's record, net of costs and before UK tax:

| 1986 to 2026 | The rule | `CBOE-BXMD` held |
| --- | --- | --- |
| Total | +2,496.6% | +5,668.1% |
| Return a year | +8.4% | +10.6% |
| Volatility | 9.2% | 15.9% |
| Sharpe ratio | +0.62 | +0.57 |
| Max drawdown | −16.8% | −47.1% |

- **Exposure:** the mean share was 72%. It was at the cap on 47% of days, and below a quarter on 13% of them. The lowest was 1.1%, in December 1987.
- **The timing did not pay in return.** Against `CBOE-BXMD` held at random times with the same exposure, the rule is at the 21st percentile (p = 0.79). So it does not qualify for the shared pool.
- **Factors:** the alpha after the Fama–French five factors and momentum is +0.9% a year, with a standard error of 0.9%.
- **After the source's sample:** from 2016, the harness gives a Sharpe ratio of +0.96 against +0.86. Before it, +0.98 against +0.76. These split figures don't subtract the bill rate.

**Did the thesis hold?** None of its three refutations came true, but the gain in Sharpe ratio is too small to tell from zero.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-BXMD` | Yes, by 0.05 |
| Maximum drawdown smaller | Yes, 16.8% against 47.1% |
| Sharpe ratio above it before 2007-02-06 | Yes, +0.69 against +0.59 |
| Drawdown below that of a constant share with the same volatility | Yes, 16.8% against 28.8% for a constant 58% |

The figures from here on, and the last two rows above, are my own computations from the record's daily returns, exposures and bill rates. They are net of costs and before UK tax. The Sharpe ratios are daily excess returns over bills, times √252, so over the whole test they give +0.58 against +0.52 and not the record's figures. The standard errors come from a bootstrap of the paired returns in blocks of 63 days. The constant share leaves out the cost of rebalancing.

| Span | Sharpe, the rule | Sharpe, `CBOE-BXMD` | Gap (standard error) | Drawdown, the rule | Drawdown, `CBOE-BXMD` |
| --- | --- | --- | --- | --- | --- |
| 1986 to 1989 | +0.72 | +0.56 | +0.16 (0.23) | −15.1% | −31.2% |
| 1990 to 1999 | +1.02 | +1.02 | −0.01 (0.12) | −11.3% | −17.8% |
| 2000 to 2007-02-05 | +0.20 | +0.17 | +0.03 (0.18) | −16.8% | −39.7% |
| 2007-02-06 to 2009 | −0.07 | −0.02 | −0.05 (0.36) | −15.0% | −47.1% |
| 2010 to 2015 | +0.45 | +0.73 | −0.28 (0.11) | −14.8% | −15.4% |
| 2016 to 2019 | +0.83 | +0.80 | +0.03 (0.18) | −9.8% | −17.7% |
| From 2020 | +0.56 | +0.48 | +0.08 (0.17) | −12.4% | −32.3% |
| All before 2007-02-06 | +0.69 | +0.59 | +0.10 (0.10) | −16.8% | −39.7% |
| All | +0.58 | +0.52 | +0.07 (0.09) | −16.8% | −47.1% |

**The smaller drawdown replicated.** It is smaller in each of the seven spans, though by little in 2010 to 2015. It is also smaller than a constant share with the same volatility gives, on the whole test and before 2007 (16.8% against 23.1%). This is the rule's clear benefit.

**The higher Sharpe ratio did not clearly replicate.** The gap in the new years is one standard error. The only span whose gap is more than two standard errors from zero is 2010 to 2015, and there the rule was worse. That is one of seven spans, so it is weak evidence too.

**October 1987 was partly luck.** `CBOE-BXMD` fell 20.1% on 19 October, and the rule fell 8.3%. The rule had cut its share from 100% to 44% on 2 October. A crash after a calm month would have met it at 100%. Without September to December 1987, the gap before 2007 falls from 0.10 to 0.05.

**The pay did not fall when variance was high.** The table groups the days by the rule's share.

| The rule's share | Days | `CBOE-BXMD` over bills, a year | Standard error |
| --- | --- | --- | --- |
| Below 0.25 | 1,351 | +15% | 11% |
| 0.25 to 0.5 | 1,614 | +7% | 8% |
| 0.5 to 0.97 | 2,325 | +7% | 4% |
| Above 0.97 | 4,882 | +7% | 2% |

The return is about the same in each group, within its error. That agrees with Moreira and Muir: variance barely predicts the return, so the same return comes with far less risk in calm months. It also shows the price of a book that never levers up. The rule gives up return in turbulent months and can't buy it back in calm ones, so it earned 2.2 points a year less.

**Against the thesis's expectation.** The lower return, the smaller volatility and drawdown, and the failed check against the benchmark were all expected.

## What it had to do without

- **Costs before 2008.** The roll cost and the spread come from quotes of 2008 to 2026. Spreads were wider before, so the early results are too good. The rule trades each month and the benchmark doesn't, so this favours the rule.
- **Live index values for the early years.** Cboe back-tested the values from before the index's launch.
- **A test of the option alone.** A covered call is mostly stock. This unit does not test whether the scale adds more to `CBOE-BXMD` than to `SPY`, so the result may be about stocks and not about the sold call.

## Literature issues opened

None. All three sources have their reviews in `docs/literature/`. No new source was read: this was an unattended run.
