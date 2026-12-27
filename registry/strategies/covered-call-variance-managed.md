# A 30-delta covered call on the S&P 500, scaled by the inverse of its variance

Draw `draw-1227120423`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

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
