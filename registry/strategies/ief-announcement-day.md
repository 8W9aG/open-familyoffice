# Intermediate Treasuries on payroll and PPI release days

Draw `draw-1203043949`: an explore draw for a daily strategy in the bond market. This thesis was written before any test.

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
