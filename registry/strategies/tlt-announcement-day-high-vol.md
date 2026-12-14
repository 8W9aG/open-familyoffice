# Long Treasuries on payroll and PPI release days when bond volatility is high

Draw `draw-1214010757`: a revise draw for a daily strategy in the bond market, of `tlt-announcement-day`. This thesis was written before any test.

## The claim

The premium that long Treasuries earn over bills on payroll and PPI release days is a payment for the release's rate risk. So it is large when that risk is large and near zero when it is small. Hold TLT, the iShares 20+ year Treasury bond ETF, from the close before each payroll or PPI release to the close of the release day, but only when TLT's volatility over the last month is above its volatility over the last year. Hold three-month bills otherwise. The rule earns more than bills, net of costs, and its Sharpe ratio is higher than the parent's.

## What this revision changes, and why

`tlt-announcement-day` held TLT on every payroll and PPI release day and was rejected. Its write-up found that the cost and the instrument were not the failure: the premium was. TLT's mean excess return over bills was 0.019% on the 597 release days (t = 0.48), against 0.010% on the other days. That is too small and too noisy to pass the deflated Sharpe ratio. The parent's halves also showed that the premium was not stable: 0.005% in 2002–2012 and 0.030% in 2013–2026.

The parent took the premium as a constant. If the premium pays for risk, it is not a constant. A standard risk-return trade-off gives an expected excess return in proportion to the variance that the holder bears (Merton's model of the market's return). The release adds a jump at 08:30 ET, and that jump is larger when rates are already moving a lot. So on a release day in a calm market, the risk is small and the premium is small, and holding TLT adds noise and cost for almost no return. On a release day in a volatile market, the risk and the premium are both large. If the premium grows with the variance and the noise grows with its square root, the Sharpe ratio of a release day grows with volatility. So a rule that holds TLT only on the release days of volatile months keeps most of the premium and drops most of the noise.

This revision tests the one change: a volatility gate on the parent's days. The ticker, the days, the clock and the benchmark do not change.

## The mechanism

The payroll and PPI releases are scheduled news that moves Treasury yields most, and their dates are public in advance. A holder of long bonds on the day carries the risk of a price jump at 08:30 ET. When rate volatility is high, as in 2008, 2013's taper scare, and 2022–2023, investors are less willing to carry that jump. Dealers and leveraged holders cut duration before the news, and those who hold through it earn a premium for it. When volatility is low, the jump is small, and few holders need to cut their risk, so there is little premium to earn. Those who lose to the rule are holders who must sell duration before a release in a volatile market.

## The sources

- Jones, Lamont and Lumsdaine (1998), "Macroeconomic news and bond market volatility", Journal of Financial Economics 47(3), 315–337. Its sample is February 1969 to December 1993, so the sample end is 1993-12-31. The journal gives the issue as March 1998 with no day, so `published` is 1998. It found that Treasury bonds earn their premium over bills on payroll and PPI release days, and that the volatility of bond returns is higher on those days. The parent's write-up records how the paper was read. The volatility gate is not from this paper: it is this revision's own condition, from the risk-return trade-off above.
- `tlt-announcement-day` and `ief-announcement-day`: the parent and the family's root, both rejected.
- No new source was read. This run is unattended, so it uses only the literature already in `docs/literature/`, and none of those pages covers a volatility-conditioned announcement premium.

## What the dependency graph says

`TLT` has no research report in `docs/tickers/`, so no edge into it is read here. The rule uses no graph edge: its signal is the release calendar and TLT's own volatility.

## The exact rule

- Ticker traded: TLT, read with dividends reinvested. Benchmark: cash, the three-month bill rate (`benchmark: cash`).
- Events: `macro-calendar`'s `release.50` (the Employment Situation) and `release.46` (the PPI), each at 08:30 ET, known from 00:00 ET of the day before.
- Horizon: daily. The rule acts at 00:00 ET of day d, fills at d's close, and holds to the next close.
- The release condition, as in the parent: for either release, `before(release, 48 hours)` and not `before(release, 24 hours)`.
- The volatility condition: the standard deviation of TLT's one-day price changes over the last 21 bars is above that over the last 252 bars (`fast: 21`, `slow: 252`).
- Hold TLT on day d when both conditions hold. Otherwise hold bills.
- Parameters: `lead_hours: 48` and `near_hours: 24`, as in the parent. `fast: 21` (one month) and `slow: 252` (one year) were chosen before the test as the usual month and year, and were not searched. The spec names `family: ief-announcement-day`, so the deflated Sharpe ratio counts the family's five trials.
- Limits, as in the parent: a Monday release is missed, and FRED's release days include a few revision-only days.

## The result expected, and what refutes it

Expected: TLT held on about half of the parent's 597 release days, about 12 days a year. On those days, a mean excess return over bills of about 0.05% to 0.10%, about three to five times the parent's 0.019%. With about 12 days a year, that is about 0.6% to 1.2% a year over bills before costs, in a book that is in bills nine days in ten. So the net Sharpe ratio is above the parent's -0.00 and above 0, and the deflated Sharpe ratio passes the harness's level.

Refuted if the net mean excess return over bills is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is also refuted as a revision if TLT's mean excess over bills, before costs, on the release days held is not larger than on the parent's release days that the gate leaves out. TLT starts in 2002 and the source's sample ends in 1993, so the whole backtest is out of sample.
