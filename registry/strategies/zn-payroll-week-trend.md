# 10-year Treasury futures with their trend in payroll week

Draw `draw-1219202524`: a revise draw for a daily strategy in the bond market, of `ief-payroll-week-trend`. This thesis was written before any test.

## The claim

The 10-year Treasury note carries on with its recent trend in the week up to the US payroll release, more than in other weeks. So hold the 10-year note future (ZN) for the five trading days that end at the first Friday's close: long when its price is above its two-month mean, and short when it is below. Hold three-month bills otherwise. The rule earns more than bills, net of costs.

## What this revision changes, and why

`ief-payroll-week-trend` held IEF on this rule and was rejected: Sharpe -0.61, -0.5% a year against bills' +1.8%, deflated Sharpe ratio 0.000 over four trials. Before costs, payroll week beat the other days by 0.022% a day (t = 1.75), about half of TLT's 0.053% in `tlt-payroll-week-trend`, in proportion to the two funds' durations. Its write-up named three things that it had to do without. One of them can be tested with registered data: **the 10-year note itself**. The write-up said that a 10-year futures contract would be nearer to the source's instrument, at a lower cost per unit of risk.

This revision makes that one change: it trades ZN in place of IEF. The days, the trend's length, the sign, the clock and the benchmark don't change.

- **Maturity.** ZN delivers notes of 6.5 to 10 years, and its price follows the cheapest note to deliver. So its yield is the 7-to-10-year sector, as with IEF, and close to the source's 10-year yield. The source's story is about leveraged traders, and the 10-year future is the contract that they trade.
- **Funding.** A future is unfunded. The harness leaves it out of the funded weights, and the book earns the bill rate on its notional (`docs/soundness.md`, #1129). A short future pays no borrow fee. IEF's shorts paid 0.20% a year.
- **Costs.** IEF had no quoted spread in its ticker file, so the harness estimated its spread from each day's high, low and close, and costs took about 0.04% a day in the market. ZN has no quoted spread in its ticker file either, so the harness estimates it in the same way. So this revision does not remove the cost estimator. It tests whether the future's estimated costs, its funding and its longer history change the result.
- **History.** Yahoo's ZN series starts in 2000, about two years before IEF. So about two years of the run fall inside the source's sample, which ends on 2002-09-30.

What is known before this test: ZN's price and IEF's price move together, with durations of about 6 and 7.5 years. So ZN's result before costs is likely to look like IEF's, a little smaller. The test is whether a cheaper, unfunded instrument at the source's maturity keeps the gross edge after costs. No return of ZN in this rule's window was looked at before this thesis was committed.

## The mechanism

The payroll report is the scheduled event that moves Treasuries most, and its date is public. Ilmanen and Byrne's explanation is capitulation: traders on the wrong side of the recent move are more likely to close a losing position before a large event than traders with a gain. So before the release, the losers of the trend buy what rose or sell what fell, and the trend runs on. Those who lose to the rule are the traders who cut their losing positions late, at the prices that this pressure makes. The leveraged positions that the story needs are largest in the 10-year note future. The source doesn't test the story with data on positions.

## The sources

- Ilmanen, A. and Byrne, R. (2003), "Pronounced Momentum Patterns Ahead of Major Events", *The Journal of Fixed Income* 12(4), 73–80, March 2003, as summarised in the family's theses. Its sample is July 1986 to September 2002, so the sample end is 2002-09-30. AQR's page dates it 31 March 2003.
  - The trend is the yield five business days before the release less its mean over 45 to 5 business days before it. The week runs from the previous Friday's close to the announcement day's close.
  - The 10-year yield's move in payroll week had the trend's sign 60.0% of the time, against 52.7% in all weeks. After a rising trend the yield rose 2.1 bp on average, and after a falling trend it fell 4.3 bp (Z = 3.0 for the difference).
- `ief-payroll-week-trend`, `tlt-payroll-week-trend`, `tlt-announcement-day`, `tlt-announcement-day-high-vol` and `ief-announcement-day`: the family, all rejected.

## What the dependency graph says

`docs/tickers/` has no report for ZN or IEF, and the graph's committed summary (`registry/graphs/all.json`) holds only counts of edges. The rule rests on the calendar and ZN's own price, and uses no edge of the graph.

## The exact rule

- Ticker traded: ZN, Yahoo's continuous front-month series, back-adjusted by ratio at each roll (`registry/tickers/ZN.yaml`). Benchmark: cash, the three-month bill rate (`benchmark: cash`).
- Horizon: daily. The rule acts at the start of day d, reads the closes to d − 1, fills at d's close, and holds to the next close.
- **The week.** Hold when `macro-calendar`'s `market.ahead` says that the next monthly option expiry is 11 to 15 weekdays away: from the close of the Friday before the month's first Friday to the close of the first Friday.
- **The direction.** ZN's last close less the mean of its last 41 closes: long when it is above 0, short when it is below.
- **The size.** One unit of notional per unit of capital, the same exposure as the parent's IEF position.
- Otherwise: bills.
- Parameters: `near: 11`, `far: 15`, `trend: 41`, as in the parent. They come from the source and weren't searched. The spec names `family: ief-announcement-day`, so the deflated Sharpe ratio counts six trials.

## The result expected, and what refutes it

Expected: the source's average move with the trend is about 3 bp of yield a week. ZN's duration is about 6 years, so that is about 0.18% a release week, or about 2% a year over bills before costs, and less after publication. After costs, the net Sharpe ratio is above 0 and above the parent's -0.61, and the deflated Sharpe ratio passes the harness's level.

Refuted if the net mean excess return over bills is at or below 0, or if the deflated Sharpe ratio is below the harness's level. The change of instrument is refuted as a fix if the net Sharpe ratio is not above the parent's -0.61. The run after 2002-09-30 is out of sample.
