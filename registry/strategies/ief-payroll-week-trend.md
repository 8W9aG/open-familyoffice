# Intermediate Treasuries with their trend in payroll week

Draw `draw-1213103851`: a revise draw for a daily strategy in the bond market, of `tlt-payroll-week-trend`. This thesis was written before any test.

## In brief

- **Claim:** Intermediate Treasuries carry on with their recent trend in the week up to the US payroll release.
- **Rule:** Hold IEF for the five days to each first Friday's close, long above its 41-day mean and short below it, else bills.
- **Result:** Sharpe -0.72 and -0.9% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 29%; rejected.

## The claim

Intermediate Treasuries carry on with their recent trend in the week up to the US payroll release, more than in other weeks. So hold IEF, the iShares 7-10 year Treasury bond ETF, for the five trading days that end at the first Friday's close: long when its price is above its two-month mean, and short when it is below. Hold three-month bills otherwise. The rule earns more than bills, net of costs.

## What this revision changes, and why

`tlt-payroll-week-trend` held TLT on this rule and was rejected. Its net return was above bills (+3.1% a year against +1.8%), but its deflated Sharpe ratio was 0.003 and StepM didn't separate it from 0. In its write-up, the trend in payroll week beat the other days by 0.053% a day (t = 1.84): the source's sign, not its size. The trend held through the week in 51.5% of weeks, against the source's 60.0% for the 10-year yield.

The write-up named three differences from the source that were known before the test. One of them can be removed with registered data: **the instrument**. The source measures the 10-year yield. TLT holds bonds of 20 years and more, whose yields move less and whose positions are held by other traders (pension funds and insurers that match long liabilities, not the leveraged traders that the source's capitulation story is about). IEF holds 7-to-10-year notes, so its yield is close to the source's 10-year yield. The parent kept TLT only because TLT was the unit under revision.

This revision makes that one change. The days, the trend's length, the sign, the clock and the benchmark don't change. The other two differences stay: `macro-calendar` shows a payroll release only from the day before, so the window still ends on the first Friday; and the trend is still read each day, not fixed at the week's start. Fixing the trend at the week's start was looked at after the parent's test, so it would be a choice made with hindsight. This revision doesn't make it.

What is known before this test: IEF and TLT move together, so IEF's result is likely to look like a scaled-down copy of TLT's. The test is whether the source's own maturity makes the edge clearer relative to its risk. No return of IEF in this rule's window was looked at before this thesis was committed.

## The mechanism

The payroll report is the scheduled event that moves Treasuries most, and its date is public. Ilmanen and Byrne's explanation is capitulation: traders on the wrong side of the recent move are more likely to close a losing position before a large event than traders with a gain. So before the release, the losers of the trend buy what rose or sell what fell, and the trend runs on. Those who lose to the rule are the traders who cut their losing positions late, at the prices that this pressure makes. The leveraged positions that the story needs are larger in the 10-year note, the benchmark of the futures market, than in the long bond. The source doesn't test the story with data on positions.

## The sources

- Ilmanen, A. and Byrne, R. (2003), "Pronounced Momentum Patterns Ahead of Major Events", *The Journal of Fixed Income* 12(4), 73–80, March 2003, as summarised in the parent's thesis. Its sample is July 1986 to September 2002, so the sample end is 2002-09-30. AQR's page dates it 31 March 2003.
  - The trend is the yield five business days before the release less its mean over 45 to 5 business days before it. The week runs from the previous Friday's close to the announcement day's close.
  - The 10-year yield's move in payroll week had the trend's sign 60.0% of the time, against 52.7% in all weeks. After a rising trend the yield rose 2.1 bp on average, and after a falling trend it fell 4.3 bp (Z = 3.0 for the difference).
- `tlt-payroll-week-trend`, `tlt-announcement-day` and `ief-announcement-day`: the family, all rejected.

## What the dependency graph says

`docs/tickers/` has no report for IEF or TLT, and the graph's committed summary (`registry/graphs/all.json`) holds only counts of edges. The rule rests on the calendar and IEF's own price, and uses no edge of the graph.

## The exact rule

- Ticker traded: IEF. Benchmark: cash, the three-month bill rate (`benchmark: cash`).
- Horizon: daily. The rule acts at the start of day d, reads the closes to d − 1, fills at d's close, and holds to the next close.
- **The week.** Hold when `macro-calendar`'s `market.ahead` says that the next monthly option expiry is 11 to 15 weekdays away: from the close of the Friday before the month's first Friday to the close of the first Friday.
- **The direction.** IEF's last close less the mean of its last 41 closes, without dividends: long when it is above 0, short when it is below.
- Otherwise: bills.
- Parameters: `near: 11`, `far: 15`, `trend: 41`, as in the parent. They come from the source and weren't searched. The spec names `family: ief-announcement-day`, so the deflated Sharpe ratio counts four trials.

## The result expected, and what refutes it

Expected: the source's average move with the trend is about 3 bp of yield a week. IEF's duration is about 7.5 years, so that is about 0.2% a release week, or about 2% to 3% a year over bills before costs, and less after publication. The net Sharpe ratio is above 0, and above the parent's +0.21, and the deflated Sharpe ratio passes the harness's level.

Refuted if the net mean excess return over bills is at or below 0, or if the deflated Sharpe ratio is below the harness's level. The change of instrument is refuted as a fix if the net Sharpe ratio is not above the parent's +0.21. IEF starts in July 2002 and the source's sample ends in September 2002, so almost all the run is out of sample.

## The result

**Rejected.** Run on 2002-09-27 to 2026-12-11, 6,091 daily periods, from IEF's first 41 closes. It is the family's fourth trial. The three earlier members were rerun with four trials, and their verdicts didn't change (`tlt-payroll-week-trend` is now at Sharpe +0.20 on three more days of data).

| Metric | Strategy, net |
| --- | --- |
| Return a year | -0.5% |
| Volatility | 3.6% |
| Sharpe ratio | -0.61 |
| Max drawdown | -25.4% |
| Time in market | 22.9% |
| Deflated Sharpe ratio | 0.000 (level 0.95, 4 trials) |

The benchmark is cash, which earned 1.8% a year. The rule failed the excess after costs, with a mean excess over bills of -0.0088% a period, the deflated Sharpe ratio and StepM. Its costs take 121% of its Sharpe ratio before costs. The result is before tax, because the tax rules here don't cover shorts. The shorts pay a default borrow fee of 0.20% a year.

**The thesis did not hold.** It fails each of its three tests: the net excess over bills is below 0, the deflated Sharpe ratio is far below the level, and the net Sharpe ratio is below the parent's +0.21. The table gives IEF's daily return over bills, taken with the sign of its trend, before costs. It was worked out after the run from IEF's closes and dividends and the bill rate, in the same way as the parent's table.

| Days | Count | Mean a day | t |
| --- | --- | --- | --- |
| Payroll week | 1,393 | +0.018% | 1.65 |
| Other days | 4,698 | -0.004% | -0.63 |
| Payroll week, 2002–2012 | 591 | +0.015% | 0.83 |
| Payroll week, 2013–2026 | 802 | +0.021% | 1.49 |
| Payroll week, long | 754 | +0.041% | 2.71 |
| Payroll week, short | 639 | -0.008% | -0.49 |

- **Before costs, the pattern is the parent's at half the size.** Payroll week beats the other days by 0.022% a day, with t = 1.75, against TLT's 0.053% (t = 1.84). The ratio is about the ratio of the two funds' durations. So the 10-year maturity doesn't make the edge clearer relative to its risk. It only makes it smaller.
- **Costs remove it, and the cost estimate is part of why.** The gross gain is about 0.09% a release week, and the net return in the market is -0.022% a day. So costs take about 0.04% a day in the market, against about 0.005% for TLT in the parent. The difference is the cost model, not the market: TLT has a quoted spread of 1 bp in `registry/tickers/TLT.yaml`, but IEF has none, so the harness estimates IEF's spread from each day's high, low and close, as `ief-announcement-day` found. IEF's quoted spread is also about 1 bp. With it, the rule would keep most of its gross gain, but that gain is still half of TLT's, at t = 1.65, and the deflated Sharpe ratio needs far more. So the verdict doesn't rest on the cost estimate. Adding IEF's spread to its ticker file would change the costs of every IEF unit, so it isn't done in this PR. It stays under `wanted`.
- **The side that earns has flipped.** In TLT the gain came from the shorts. In IEF it comes from the longs, and the shorts lose. IEF earned 0.026% a day over bills in payroll weeks whatever its trend, against 0.001% on other days. So part of what the long side earns here is a payroll-week premium for holding bonds, the parents' thesis, not a trend. Across the two funds, no side earns in both, which is what noise would give.

These splits were made after the test. A rule that holds only the longs would be chosen with hindsight, and would be a new trial in this family.

**After the source.** The source's sample ends on 2002-09-30, so 6,089 of the 6,091 periods are after it. The mean excess over bills after the date is -0.009% a period, so the `after the source` check fails. Net of costs, the edge didn't hold out of sample.

**A check of the days held.** All 1,393 days with a position fall in the window that the thesis names, the same days that the parent held.

## What it had to do without

- **The release schedule as published in advance.** `macro-calendar` shows a payroll release only from the day before. So the rule uses the first Friday, and about one release in eight came a week later than its window. BLS's schedule, with the day that each date was announced, stays under `wanted`.
- **The 10-year note itself.** IEF holds notes of 7 to 10 years, so its duration is about 7.5 years, a little short of the on-the-run 10-year note's. A 10-year futures contract would be nearer, at a lower cost per unit of risk; `norgate-futures` and `databento-cme` are registered, and a revision could test the rule on the 10-year contract.
- **Positions.** The mechanism is that losing traders close before the release. No data here shows those trades. `cftc-cot` holds CFTC's weekly positions of leveraged money; a contract of 10-year notes in it could test whether the trend runs on more when those positions are large and losing.

## Literature issues

- Ilmanen and Byrne (2003): #2336, still open. No new source was read.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -0.76% to -0.93%, and the daily Sharpe ratio over bills went from -0.678 to -0.725. The figures above, other than those in the summary, are from earlier runs.
