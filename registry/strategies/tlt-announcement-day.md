# Long Treasuries on payroll and PPI release days

Draw `draw-1203152249`: a revise draw for a daily strategy in the bond market, of `ief-announcement-day`. This thesis was written before any test.

## In brief

- **Claim:** Long Treasuries earn a larger premium than intermediate ones on payroll and PPI release days.
- **Rule:** Hold TLT from the close before each payroll or PPI release to the close of the release day, else bills.
- **Result:** Sharpe -0.00 and +1.7% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 17%; rejected.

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

## The result

**Rejected.** Run on 2002-08-01 to 2026-12-02, 6,124 daily periods, from TLT's first bars. It is the family's second trial, so the deflated Sharpe ratio counts two. The parent's record was rerun with two trials, and its verdict did not change.

| Metric | Strategy, net |
| --- | --- |
| Return a year | +1.6% |
| Volatility | 4.8% |
| Sharpe ratio | -0.01 |
| Max drawdown | -16.8% |
| Time in market | 9.7% |
| Deflated Sharpe ratio | 0.004 (level 0.95, 2 trials) |

The benchmark is cash, which earned 1.8% a year. The rule held TLT on the same 597 release days as the parent. It failed the deflated Sharpe ratio, StepM and the excess after costs and tax: its mean excess over bills is -0.000002 a period. Its costs take 25% of its Sharpe ratio before costs, within the trading-speed limit. The parent's costs took 255%.

**The thesis did not hold.** From TLT's adjusted closes and the bill rate (DTB3), TLT's mean excess return over bills was 0.019% on the 597 release days (t = 0.48), against 0.010% on the other 5,528 days (t = 0.80). The thesis expected 0.03% to 0.13%. The release-day premium is about the same as IEF's 0.016%, not twice as large, and it is not different from 0. So the premium did not scale with duration: what TLT added was risk, not premium. By halves, the release-day mean was 0.005% in 2002–2012, against 0.032% on other days, and 0.030% in 2013–2026, against -0.008%. This is the same pattern as IEF: nothing before 2013, and a small, noisy release-day premium after it.

The revision did fix one thing. The cost was no longer most of the result: the trading-speed check passes, and the net loss to bills is 0.2% a year, not the parent's 3.7%. But a premium of 2 bp a day is too small and too noisy to pass the deflated Sharpe ratio. Neither the instrument nor the cost was the failure. The premium is the failure.

**After the source.** The source's sample ends in December 1993 and TLT starts in 2002, so all 6,124 periods are after it. The mean excess over the benchmark after the date is -0.0002% a period. The edge did not survive out of sample, in either the intermediate or the long bond.

**Rerun on 2026-12-09.** `tlt-payroll-week-trend` is the family's third trial, so this record was rerun to count three. The run now ends on 2026-12-08. The Sharpe ratio is -0.00 and the return is +1.7% a year. The verdict is still rejected.

## What it had to do without

- **The 30-year bond itself.** TLT holds bonds of 20 years and more, so it is a little shorter than the paper's 30-year constant-maturity bond. The paper's own instrument, from FRED's yields with a duration model, is recorded under `wanted`.
- **TLT's quoted spread.** The harness estimates the spread from each day's range, which is widest on news days. This is recorded under `wanted`.
- **Savor and Wilson (2013).** Cambridge returned 404 and SSRN refused the fetch, so the paper's bond results could not be read. Neither the rule nor the dates depend on it.
- **The release days as scheduled.** As in the parent: the 5 Monday releases since 2002 are missed, and FRED's days include a few days with only revisions.

## Literature issues

- Jones, Lamont and Lumsdaine (1998): #1578, opened for the parent.
- Savor and Wilson (2013): #1111.
