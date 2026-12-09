# Long Treasuries with their trend in payroll week

Draw `draw-1209040209`: a revise draw for a daily strategy in the bond market, of `tlt-announcement-day`. This thesis was written before any test.

## The claim

Long Treasuries carry on with their recent trend in the week up to the US payroll release, more than in other weeks. So hold TLT, the iShares 20+ year Treasury bond ETF, for the five trading days that end at the first Friday's close: long when its price is above its two-month mean, and short when it is below. Hold three-month bills otherwise. The rule earns more than bills, net of costs.

## What this revision changes, and why

`ief-announcement-day` and `tlt-announcement-day` held a bond long over each payroll and PPI release day, for a premium paid to the holder of rate risk. Both were rejected. TLT's mean excess return over bills on the release days was 0.019% (t = 0.48), about what it earned on other days. The longer bond added risk, not premium. The write-up concludes that the premium itself is the failure, not the instrument or the cost.

So this revision keeps the bond and the event, and drops the premium. It changes two things, which belong to one source:

- **The direction.** The position follows the bond's own trend, so it doesn't need bonds to rise on average at the release.
- **The days.** It holds the five days up to the release's close, not the release day alone. PPI is dropped, because the source doesn't test it.

The parents' results by half were known before this thesis. They say nothing about a trend or about the days before a release, and no return in this rule's window was looked at before the thesis was committed.

## The mechanism

The payroll report is the scheduled event that moves Treasuries most, and its date is public. Ilmanen and Byrne's explanation is capitulation: traders on the wrong side of the recent move are more likely to close a losing position before a large event than traders with a gain. So before the release, the losers of the trend buy what rose or sell what fell, and the trend runs on. Those who lose to the rule are the traders who cut their losing positions late, at the prices that this pressure makes. Their explanation is a conjecture, which the source doesn't test with data on positions.

## The sources

- Ilmanen, A. and Byrne, R. (2003), "Pronounced Momentum Patterns Ahead of Major Events", *The Journal of Fixed Income* 12(4), 73–80, March 2003. The full text was read, from AQR's site. Its sample is July 1986 to September 2002 ("7/86–9/02", 193 payroll releases), so the sample end is 2002-09-30. AQR's page dates it 31 March 2003.
  - The trend is the yield five business days before the release less its mean over 45 to 5 business days before it. The week runs "from the previous Friday close to the announcement day close".
  - The 10-year yield's move in payroll week had the trend's sign 60.0% of the time, against 52.7% in all weeks. After a rising trend the yield rose 2.1 bp on average, and after a falling trend it fell 4.3 bp (Z = 3.0 for the difference). The same gap over all days was +0.4 and -0.8 bp.
  - The week after the release had a mild reversal: 48.7% continuation.
  - It gives no result after costs, and it doesn't test the 30-year bond.
- `tlt-announcement-day` and `ief-announcement-day`: the parents, both rejected.

## The exact rule

- Ticker traded: TLT. Benchmark: cash, the three-month bill rate (`benchmark: cash`).
- Horizon: daily. The rule acts at the start of day d, reads the closes to d − 1, fills at d's close, and holds to the next close.
- **The week.** Hold when `macro-calendar`'s `market.ahead` says that the next monthly option expiry is 11 to 15 weekdays away. That expiry is the third Friday, so 15 is the Friday before the month's first Friday and 11 is the Thursday before it. So the position runs from the close of the Friday before to the close of the first Friday.
- **The direction.** TLT's last close less the mean of its last 41 closes, without dividends: long when it is above 0, short when it is below. A bond fund's price without its coupons moves against its yield, so this is the source's trend with its sign turned. Days 45 to 5 before the release are 41 days.
- Otherwise: bills.
- Parameters: `near: 11`, `far: 15`, `trend: 41`. They come from the source and weren't searched. The spec names `family: ief-announcement-day`, so the deflated Sharpe ratio counts three trials.

Three differences from the source were known before the test:

- **The release isn't always on the first Friday.** The calendar shows each release only from the day before, so a rule can't count five days down to it. From August 2002 to November 2026, FRED lists 298 release days. The window ends on the release day, or one weekday from it, on 255 of them. On 36, the release came on the second Friday, so the window ends a week early. The other 7 are releases moved by a shutdown or days with only revisions.
- **The trend is one day older, and it is read again each day.** The first fill uses the close of the day before. If the price crosses its mean inside the week, the position turns.
- **TLT, not the 10-year yield.** The source's 10-year bond is nearer to IEF. TLT is kept because it is the unit under revision, and because its spread is quoted at 1 bp.

## The result expected, and what refutes it

Expected: the source's average move with the trend is about 3 bp of yield a week. TLT's duration is about 17 years and long yields move less than the 10-year's, so that is about 0.2% to 0.5% a release week, or 2% to 6% a year over bills before costs. After publication a smaller effect is likely. The net Sharpe ratio is above 0, and the deflated Sharpe ratio passes the harness's level.

Refuted if the net mean excess return over bills is at or below 0, or if the deflated Sharpe ratio is below the harness's level. The mechanism is also refuted if TLT's return with its trend, before costs, isn't larger on the payroll-week days than on the other days: then it is a plain trend rule, held a quarter of the time. TLT starts in July 2002 and the source's sample ends in September 2002, so almost all the run is out of sample.
