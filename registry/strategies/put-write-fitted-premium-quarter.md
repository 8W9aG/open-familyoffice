# Sell S&P 500 puts for a quarter while the variance premium is above the level at which stocks are forecast to pay

Draw `draw-1230064905`: a revise draw for `iron-condor-premium-above-normal`, a quarterly strategy in the options market. This thesis is committed before any test. It is the ninth trial of its family.

## In brief

- **Claim:** Selling S&P 500 puts pays best while the variance premium is above the level at which stocks are forecast to pay.
- **Rule:** Each quarter, hold `CBOE-PUT` while VIX² less `SPY`'s 21-day range variance is above 53.1, else bills.
- **Result:** Sharpe +0.45 against CBOE-PUT's +0.53 from 2007 to 2026, with a drawdown of 34% against 37%; rejected.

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

## The test

`uv run python scripts/backtest.py put-write-fitted-premium-quarter`, on 2026-12-30. It ran on daily bars from 2007-04-03 to 2026-12-29 (4,967 periods, 237 months), with the spread and the monthly roll cost. It ran the rule once, and no parameter changed after the thesis. It is the ninth trial of its family.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.309 over 9 trials, below the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and tax, the monthly Sharpe ratio over bills is 0.056 below that of `CBOE-PUT` held (one-sided p = 0.98).

The table is from the record. It is net of costs and before UK tax.

| 2007 to 2026 | The rule | CBOE-PUT held |
| --- | --- | --- |
| Total | +190.5% | +275.3% |
| Return a year | +5.6% | +6.9% |
| Volatility | 12.4% | 13.9% |
| Sharpe ratio | +0.45 | +0.53 |
| Max drawdown | −33.9% | −37.2% |

- **Exposure:** it held `CBOE-PUT` for 77% of the days, in 14 spells.
- **Factors:** the beta to the market is 0.48. The alpha after the Fama–French five factors and momentum is −1.3% a year (standard error 1.8%).
- **Random dates:** the rule lands at the 51st percentile of random holdings with the same exposure (p = 0.49).
- **Shared pool:** it doesn't qualify.
- **After the source.** The edge did not hold. After 2007-12-31, the harness's split gives a Sharpe ratio of +0.59 against +0.65, with a mean excess of −0.006% a period. The split does not subtract bills.

**Did the thesis hold?** No. Three of its four refutations came true. The drawdown is the exception, by 3.3 points.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-PUT` | No, +0.45 against +0.53. The 95% interval of the gap is −0.23 to +0.13 |
| Drawdown smaller than that of `CBOE-PUT` | Yes, 33.9% against 37.2% |
| `CBOE-PUT` returned more over bills on the days held than on the days out | No, +6.0% a year against +6.5%, with standard errors of 3.6 and 6.2 points. The 95% interval of the gap is −12.2 to +10.8 points |
| Above the 79.1st percentile of random holdings | No, the 51st |

The intervals, the third row and the rest of this section are my own sums from the record and the stored prices. The intervals come from a circular block bootstrap with blocks of 21 days and 2,000 draws.

**The forecast did not sort the quarters at all.** `CBOE-PUT` earned a mean of 1.49% over bills in the 61 quarters held (standard error 0.86) and 1.49% in the 18 quarters out (standard error 0.96). So the rule gave up a fifth of the return and gained nothing for it.

**The five worst quarters were all held.** `CBOE-PUT` lost to bills by 23.6% in 2008 Q4, 21.0% in 2020 Q1, 11.9% in 2010 Q2, 11.8% in 2018 Q4 and 11.3% in 2011 Q3. The sixth, 2022 Q2 at 9.1%, was the only large loss that the rule missed. Its worst miss the other way was the rebound of 2020 Q2, when `CBOE-PUT` beat bills by 11.0%. Each shock came inside a quarter that began with a normal premium, apart from 2008 Q4.

**By span.** These are Sharpe ratios over bills from daily returns, times √252, so their level differs from the first table. Each cell then gives the drawdown.

| Span | The rule | CBOE-PUT held |
| --- | --- | --- |
| 2007 to 2009 | +0.07, −33.9% | +0.09, −37.2% |
| 2010 to 2015 | +0.71, −14.7% | +0.74, −14.7% |
| 2016 to 2019 | +0.55, −15.6% | +0.55, −15.6% |
| 2020 to 2026 | +0.31, −28.9% | +0.47, −28.9% |
| All | +0.37, −33.9% | +0.44, −37.2% |

**One day of the VIX decided the worst quarter.** The signal is two sessions old when the rule trades, because of when FRED posts the VIX and when Cboe's bars are stamped. For 2008 Q4 the rule read the close of 29 September, when the VIX jumped to 46.7. The premium was then 98, so it held. A day later the VIX was 39.4 and the premium was −699. I rebuilt the premium with exact logarithms. It agrees with the harness in 77 of 79 quarters. One of the other two is a tie at 53.1. The other is 2012 Q1, where a signal one session old agrees.

I then moved the day of each input, after the test. With the variance and the VIX each read zero to three sessions before the quarter, in five other combinations, the daily Sharpe ratio over bills runs from +0.47 to +0.54, before the cost of the switches. `CBOE-PUT` held has +0.44, and the rule as built has +0.37. So the result as built is at the unlucky end, and the ranking against the benchmark depends on one day. These are not results, and they chose nothing. A gate that needs the right day of September 2008 is not an edge that this sample can show.

**What the revision fixed, and what it did not.**

- **The position now has a return,** +5.6% a year from 2007, against +2.1% from 1998 for the drawn unit. That is the return of `CBOE-PUT`, and holding it at all times earned more.
- **The line** put the rule in for 77% of the days, as expected, but it chose no better than chance.
- **The better measure did not help.** Ranges and gaps against daily closes would change the decision in about 12 of the 79 quarters, and the choice still landed at the median of random dates.

**What I expected and what came.** The time in the market was in the expected range. The Sharpe ratio was 0.08 below `CBOE-PUT`, where I expected 0.00 to 0.10 above it.

**The family.** The eight other members ran again with this ninth trial, at their own run times. Their returns did not change, and each stays rejected.

**What comes next.** Nine trials have now read the variance premium on six positions, and two more measures sit in `put-write-variance-managed`. A quarterly switch has about 80 decisions since 2007, and five quarters carry the losses. So no quarterly gate on this sample can be told from luck. I would stop revising this family unless option quotes from before 2007 add more crashes.

## What it had to do without

- **Five-minute returns.** The source uses them, and the line of 53.1 was fitted on them. This rule uses daily ranges and gaps. The `wanted` entry names the dataset.
- **A fresh signal.** The VIX and the variance are two sessions old at the trade.
- **Prices before 2007, and a roll cost for each month.** The registry charges one mean cost of 2008 to 2026, which is too low in a crisis.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. This was an unattended run, and it read no new source.
