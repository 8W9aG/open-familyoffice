# Put-writing on the S&P 500, scaled by the inverse of its variance

Draw `draw-1224083918`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## The claim

Each week, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month) at the share c / σ², capped at 1. Here σ² is the annualised variance of its last 21 daily returns and c is 0.10². Hold three-month Treasury bills with the rest. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held, with a smaller maximum drawdown.

## The mechanism

The seller of a put is paid to carry the risk of a fall. The buyers want insurance, and pay more for it on average than it is worth. That is the variance risk premium.

The seller's risk is not constant. After a fall, the put is in the money and moves almost one for one with the index, while the index itself moves more. The premium of a put already sold is fixed until the next monthly roll, so the seller carries more risk for no more pay. Volatility persists for weeks, so last month's variance predicts next week's. If the pay does not rise as fast as the variance, a seller who cuts the position in turbulent weeks earns more for each unit of risk. The other side is the holder who keeps a fixed position through turbulence.

The case against it is also clear. Puts sold after a jump in volatility carry the richest premium, and stocks often rebound then. A rule that cuts the share after a crash can miss both.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance* 72(4). Its review is `docs/literature/volatility-managed-portfolios.md`. The sample ends in 2015. It scales stock, factor and currency portfolios each month by the inverse of the last month's variance. It does not scale a portfolio that sells options, and it does not act weekly. Both are this thesis's own step.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003.

**Hindsight.** I know that put-writing lost heavily in the autumn of 2008 and in March 2020, and that stocks rebounded fast after March 2020. I also read the results of the repo's other volatility-managed rules. `spy-variance-target-hourly` cut `SPY`'s drawdown from 56% to 37% and raised its Sharpe ratio from +0.39 to +0.45. So a smaller drawdown here is no surprise, and it is weak evidence.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: weekly, on daily bars.
- Share: min(1, 0.01 / σ²), with σ² the annualised variance of the last 21 daily returns of `CBOE-PUT`. The rest is in three-month Treasury bills.
- Parameters: `window: 21` bars, the source's month. `target: 0.01` is a 10% annual volatility squared. It is a round number that I set without measuring `CBOE-PUT`. Neither is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: a share of 1 in most weeks and below 0.25 in crises. The return a year is below that of `CBOE-PUT` held, because the book holds bills part of the time and never levers up. So the check on the mean excess return over the benchmark will probably fail, even if the thesis holds.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The Sharpe ratio is at or below that of `CBOE-PUT` held in the years after 2015, the end of the source's sample.
