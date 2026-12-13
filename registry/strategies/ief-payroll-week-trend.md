# Intermediate Treasuries with their trend in payroll week

Draw `draw-1213103851`: a revise draw for a daily strategy in the bond market, of `tlt-payroll-week-trend`. This thesis was written before any test.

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
