# Sell S&P 500 puts for a quarter while the variance premium is above the level at which stocks are forecast to pay

Draw `draw-1230064905`: a revise draw for `iron-condor-premium-above-normal`, a quarterly strategy in the options market. This thesis is committed before any test. It is the ninth trial of its family.

## The claim

At the start of each quarter, take the variance premium: the variance that the VIX prices, less the variance that `SPY` has just realised. Hold `CBOE-PUT` (the copied Cboe S&P 500 PutWrite Index) while the premium is above 53.1 percent squared a year. That is the level at which the one-quarter forecast of Bollerslev, Tauchen and Zhou (2009) crosses zero. Hold three-month Treasury bills otherwise. After costs, this earns a higher Sharpe ratio than `CBOE-PUT` bought and held, with a smaller maximum drawdown.

## What failed in the drawn unit, and what this changes

The drawn unit held `CBOE-CNDR` (the iron condor) while the premium was above its five-year median. It was rejected, with a Sharpe ratio of +0.02 against +0.08 for the condor held. Its write-up gives three likely reasons. This revision answers two of them.

- **The position had no pay.** The condor has earned nothing over bills since 2008. The source forecasts the return on stocks, and the condor has little stock exposure. `CBOE-PUT` has both parts: about half the exposure of stocks, and the premium of a sold option with no bought wings. So the forecast is about the position held.
- **The line gave up good quarters.** The median put the rule in bills for half the time, whatever the forecast said. The new line is the source's own: its fitted return is −2.08 + 0.47 × premium, which is zero at 4.43 a month, or 53.1 a year.
- **One reading serves three rolls.** This stays, because the draw is quarterly.

It also changes the measure. The last trial of the family, `sell-calls-ordinary-premium`, ended with this: a revision needs a better measure of the premium, such as intraday returns. The source sums five-minute returns and the overnight return. No registered dataset holds five-minute returns back to 2007. The high, the low and the open of each day are registered, though. Parkinson (1980) shows that a day's range holds as much about the variance as about five closes. So this rule adds each day's range variance and its squared overnight gap. That is the nearest registered match to the source's measure, and the source's line of 53.1 was fitted on that measure and not on daily closes.

## The mechanism

A put seller insures stocks against a fall. When the premium is wide, buyers pay more than the recent variance justifies, and the source finds that stocks also return more over the next quarter. The put seller collects both. When the premium is thin or negative, realised variance has caught up with the price of insurance, and the seller is paid too little for a shock that is under way. Who loses: funds that must buy protection after a scare, at any price, because their risk limits bind.

The case against it is strong:

- **The gate rarely says no.** The premium was above 53.1 on 77% of the days in `es-variance-premium-quarter-hold`. So the rule decides on few quarters, and one crash can settle the result.
- **A quarter is long.** A calm reading on the first day of January 2020 says nothing about March.
- **The forecast has been weak since 2008.** That same unit found that `ES` earned 3.0% over bills in the 63 days after a high premium and 2.5% after a low one, with t = 0.39.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It is the main source. Its sample ends on 2007-12-31, and it was published online on 2009-02-12. Nearly all of this test is after the sample.
- Parkinson, M. (1980). The Extreme Value Method for Estimating the Variance of the Rate of Return. *Journal of Business* 53(1). Its review is `docs/literature/parkinson-extreme-value-variance.md`. It gives the range variance.

Neither tests a sold put.

**Hindsight.** I read these write-ups before I wrote this, so the choice of position isn't blind:

- The drawn unit, and the `In brief` lines of the family's other members.
- `put-write-variance-premium`: a weekly gate at zero on `CBOE-PUT` with daily closes. Sharpe ratio +0.61 against +0.51, candidate.
- `put-write-range-variance`: a weekly gate at zero with five days of ranges and gaps. Sharpe ratio +0.53 against +0.52, candidate. It landed at the 41st percentile of random timing.

Those two are in the family `put-write-variance-managed`, and this unit is close to them. It differs in the quarter, the 21-day window and the line. So the DSR of this family, which counts nine trials, still understates how often the project has tried this idea. I have computed no return of `CBOE-PUT` by quarter or by the size of the premium.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`. The report on `CBOE-CNDR` says that the latest build has no usable edge for that ticker. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held. `SPY` is read and never held.
- Rebalance: quarterly, on daily bars.
- Implied variance: the square of FRED's `VIXCLS`, as known then.
- Realised variance: the mean over `SPY`'s last 21 days of the range variance, (ln(high / low))² / (4 ln 2), plus the squared overnight gap, (ln(open / prior close))². It is put in percent squared a year. The rule takes x + 1/x − 2 for the square of ln x, as `put-write-range-variance` does.
- Condition: implied less realised variance is above 53.1. When it is true, all in `CBOE-PUT`. When it is false, all in bills.
- Parameters: `window: 21` bars is the source's month, and `cut: 53.1` is the source's zero. Neither is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: the rule holds `CBOE-PUT` for 75% to 90% of the days. Its Sharpe ratio is 0.00 to 0.10 above that of `CBOE-PUT`. A gap of that size will probably fail the check on the excess over the benchmark.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- `CBOE-PUT` returned no more over bills, on average, on the days that the rule held it than on the days that it did not. This is the direct test of the forecast.
- The rule lands at or below the 79.1st percentile of random holdings with the same exposure, where `put-write-variance-premium` landed.
