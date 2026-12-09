# Intermediate Treasuries on payroll and PPI release days

Draw `draw-1203043949`: an explore draw for a daily strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** Treasuries earn their premium on the days of the payroll and PPI releases.
- **Rule:** Hold IEF from the close before each payroll or PPI release to the close of the release day, else bills.
- **Result:** Sharpe -1.44 and -1.9% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 42%; rejected.

## The claim

Treasury bonds earn their premium over bills on the days when the Employment Situation or the Producer Price Index is released, and earn nothing on other days. So hold IEF, the iShares 7-10 year Treasury bond ETF, from the close of the day before each payroll or PPI release to the close of the release day, and three-month bills otherwise. The rule earns more than bills, net of costs, with IEF held on about one day in ten.

## The mechanism

The payroll and PPI releases are the scheduled news that moves Treasury prices most, and their dates are public in advance. On those days a holder of bonds carries much more risk than on other days: the price can jump at 08:30 ET. Investors who bear that known, concentrated risk ask for a premium, so the expected return on a release day is higher. That is a time-series risk and return trade-off: the volatility is predictable, so the premium is too. The ones who lose to it are holders who must hedge or sell bonds before the news, such as dealers and leveraged holders who cut their risk ahead of releases. They pay the premium to whoever holds through the release.

## The sources

- Jones, Lamont and Lumsdaine (1998), "Macroeconomic news and bond market volatility", Journal of Financial Economics 47(3), 315–337 (March 1998). It was NBER Working Paper 5446, "Public Information and the Persistence of Bond Market Volatility", January 1996. The working paper states that its analysis "begins then [February 1969] and extends through December 1993", so the sample end is 1993-12-31. The journal gives the issue as March 1998 with no day, so `published` is the year, 1998. The paper uses daily excess returns over 3-month bills of constant-maturity 5-, 10- and 30-year Treasuries, from the Fed's yields, on the days the BLS released the employment report and the PPI. It states: "For the pooled announcement dates, excess returns are .084%, .098%, and .132% for the 5-, 10-, and 30-year bonds, on average, compared with negative excess returns for non-announcement dates." With day-of-the-week dummies, "excess returns are .045 percent higher on announcement days", with t-statistics "between 1.5 and 2.5", and the days before and after a release "do not have high return". A footnote warns that "the size and significance of this effect ... appears to be dependent on the sampling period used". The working paper was read from NBER's scanned copy, with OCR.
- Savor and Wilson (2013), "How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements", Journal of Financial and Quantitative Analysis: a later study of the same premium on stocks, cited here only for context.
- `metals-macro-announcement` tests the same idea on metal futures, hourly, and `fomc-pre-window-tlt-macro` tests the hours before the releases on TLT. Neither holds a bond across a release day, close to close.

## The exact rule

- Ticker traded: IEF, read with dividends reinvested, because a bond fund pays most of its return as coupons. Benchmark: cash, the three-month bill rate (`benchmark: cash`), because the claim is a premium over bills.
- Events: `macro-calendar`'s `release.50` (the Employment Situation) and `release.46` (the PPI), each day with `released` 1 at 08:30 ET, known from 00:00 ET of the day before.
- Horizon: daily. The rule acts at 00:00 ET of each day d, fills at d's close, and holds to the next close (`registry/README.md`, *When a rule acts*).
- Hold IEF on day d when, for either release, `before(release, 48 hours)` and not `before(release, 24 hours)`: a release falls between 24 and 48 hours after 00:00 ET of day d, which is 08:30 ET of day d+1. So IEF is held from d's close through the release to the close of d+1, the paper's announcement-day return.
- Otherwise: bills.
- The parameters are `lead_hours: 48` and `near_hours: 24`. They follow from the release time and the daily clock. They were not searched.
- Limits of the rule: a release on a Monday is missed, because the bar before it is a Friday, more than 48 hours ahead. Such releases are rare. FRED's release days also include days when a release only revised data, such as the PPI's seasonal factors each February, so a few days held are not news days.

## The result expected, and what refutes it

Expected: a mean daily excess return over bills on the days held of about 0.05% to 0.1%, as the paper found for the 10-year bond, which is about 1% to 2% a year with IEF held about 24 days a year. So the net Sharpe ratio is above 0 and the deflated Sharpe ratio passes the harness's level.

Refuted if the net mean excess return over bills is at or below 0, or the deflated Sharpe ratio is below the harness's level. The source's sample ends in December 1993, and IEF's data start in 2002, so the whole backtest is out of sample. The paper itself warns that the effect depends on the sample period.

## The result

**Rejected.** Run on 2002-08-01 to 2026-12-02, 6,124 daily periods, from IEF's first bar. One trial.

| Metric | Strategy, net |
| --- | --- |
| Return a year | -1.9% |
| Volatility | 2.5% |
| Sharpe ratio | -1.45 |
| Max drawdown | -41.6% |
| Time in market | 9.7% |
| Deflated Sharpe ratio | 0.000 (level 0.95) |

The benchmark is cash, which earned 1.8% a year. The rule held IEF on 597 release days, about 24 a year, as planned. Each day held is the release day's close to close: the record's held days are the days in `release.50` and `release.46`. It failed the deflated Sharpe ratio, StepM and the excess after costs and tax. Its costs take 255% of its Sharpe ratio before costs, so the trading-speed check warns.

**The thesis did not hold, before costs or after them.** From IEF's closes (dividends included) and the bill rate in the record, IEF's mean excess return over bills was 0.016% on the 597 release days (t = 0.76), against 0.006% on the other 5,528 days (t = 1.13). That is a sixth of the 0.098% that the paper found for the 10-year bond, and it is not different from 0. By halves, the release-day mean of IEF's own return was 0.022% in 2002–2012, against 0.028% on other days, and 0.019% in 2013–2026, against 0.003%. So any release-day premium after 2012 is small and noisy, and it was absent before. After costs, the days held lost 0.065% each on average against bills. The harness estimates IEF's spread from each day's high, low and close, and a news day has a wide range, so each round trip cost about 13 bp. IEF's quoted spread is about 1 bp, so this estimate overstates the cost. But with a gross premium of 1.6 bp a day, even a 1 bp spread on each side leaves almost nothing.

**After the source.** The source's sample ends in December 1993 and IEF starts in 2002, so all 6,124 periods are after it. The mean excess over the benchmark after the date is -0.015% a period. The edge did not survive out of sample. The paper's own footnote said that it depends on the sample period.

**Rerun on 2026-12-09.** `tlt-payroll-week-trend` is the family's third trial, so this record was rerun to count three. The run now ends on 2026-12-08. The Sharpe ratio is -1.44 and the return is -1.9% a year. The verdict is still rejected.

## What it had to do without

- **Constant-maturity Treasuries before 2002.** The paper priced bonds from the Fed's constant-maturity yields from 1969. IEF starts in 2002, so the in-sample span can't be checked with the same instrument.
- **IEF's quoted spread.** The registry gives IEF no quoted spread, so the harness uses its range estimate, which is widest on news days, the only days this rule trades. This is recorded under `wanted`.
- **The release days as scheduled.** FRED's release days include days with only annual revisions, such as the PPI's seasonal factors, and a Monday release is missed.

## Literature issues

- Jones, Lamont and Lumsdaine (1998): #1578.
