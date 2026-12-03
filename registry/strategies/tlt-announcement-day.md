# Long Treasuries on payroll and PPI release days

Draw `draw-1203152249`: a revise draw for a daily strategy in the bond market, of `ief-announcement-day`. This thesis was written before any test.

## The claim

Long Treasury bonds earn a premium over bills on the days when the Employment Situation or the Producer Price Index is released, and that premium is larger than the intermediate bond's. So hold TLT, the iShares 20+ year Treasury bond ETF, from the close of the day before each payroll or PPI release to the close of the release day, and three-month bills otherwise. The rule earns more than bills, net of costs, with TLT held on about one day in ten.

## What this revision changes, and why

`ief-announcement-day` held IEF (7-10 years) on the same days and was rejected: IEF's mean excess return over bills on release days was 0.016% (t = 0.76), and each round trip's estimated cost of about 13 bp was eight times that premium. The premium per trade was too small for the cost. The source found the premium grows with maturity: 0.084%, 0.098% and 0.132% a day for the 5-, 10- and 30-year bonds. A bond's price moves with its duration, and TLT's duration (about 17 years) is about twice IEF's (about 8). So if the premium is a payment for bearing the release's rate risk, it is about twice as large in TLT, while TLT's quoted spread, about 1 bp, is the same as IEF's. This revision tests the one change: the longest bond in place of the intermediate one. The days, the clock and the benchmark do not change.

## The mechanism

The payroll and PPI releases are scheduled news that moves Treasury yields most, and their dates are public in advance. On those days a holder of bonds carries much more rate risk than on other days, because the price can jump at 08:30 ET, and the jump is larger the longer the bond. Investors who bear that known, concentrated risk ask for a premium. Those who lose to it are holders who must hedge or sell duration before the news, such as dealers and leveraged holders who cut their risk ahead of releases.

## The sources

- Jones, Lamont and Lumsdaine (1998), "Macroeconomic news and bond market volatility", Journal of Financial Economics 47(3), 315–337 (March 1998); NBER Working Paper 5446, January 1996. Its sample is February 1969 to December 1993, so the sample end is 1993-12-31, and the journal gives the issue as March 1998 with no day, so `published` is 1998. It states: "For the pooled announcement dates, excess returns are .084%, .098%, and .132% for the 5-, 10- and 30-year bonds, on average, compared with negative excess returns for non-announcement dates." A footnote warns that the effect "appears to be dependent on the sampling period used". The parent unit's write-up records how the paper was read.
- Savor and Wilson (2013), JFQA, which studies the announcement-day premium in stocks, could not be read here: Cambridge returned 404 and SSRN refused the fetch. It is not used for any rule or date (literature issue #1111).
- `ief-announcement-day`: the parent, rejected.

## The exact rule

- Ticker traded: TLT, read with dividends reinvested. Benchmark: cash, the three-month bill rate (`benchmark: cash`).
- Events: `macro-calendar`'s `release.50` (the Employment Situation) and `release.46` (the PPI), each at 08:30 ET, known from 00:00 ET of the day before.
- Horizon: daily. The rule acts at 00:00 ET of day d, fills at d's close, and holds to the next close.
- Hold TLT on day d when, for either release, `before(release, 48 hours)` and not `before(release, 24 hours)`. So TLT is held from d's close through the release to the close of d+1.
- Otherwise: bills.
- Parameters: `lead_hours: 48`, `near_hours: 24`, as in the parent. They were not searched. The spec names `family: ief-announcement-day`, so the deflated Sharpe ratio counts both trials.
- Limits, as in the parent: a Monday release is missed, and FRED's release days include a few revision-only days.

## The result expected, and what refutes it

Expected: a mean daily excess return of TLT over bills on the days held of about 0.03% to 0.13%: about twice IEF's 0.016% if the premium scales with duration, up to the paper's 0.132% for the 30-year bond. With about 24 days held a year, that is about 1% to 3% a year before costs. So the net Sharpe ratio is above 0, and the deflated Sharpe ratio passes the harness's level.

Refuted if the net mean excess return over bills is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is also refuted as a revision if TLT's release-day excess over bills, before costs, is not larger than IEF's 0.016%. TLT starts in 2002 and the source's sample ends in 1993, so the whole backtest is out of sample.
