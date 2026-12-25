# Long Treasuries on payroll and PPI release days when bond volatility is high

Draw `draw-1214010757`: a revise draw for a daily strategy in the bond market, of `tlt-announcement-day`. This thesis was written before any test.

## In brief

- **Claim:** Long Treasuries earn their payroll and PPI release-day premium when bond volatility is high.
- **Rule:** Hold TLT from the close before each payroll or PPI release to the release day's close when its month's volatility exceeds its year's, else bills.
- **Result:** Sharpe +0.06 and +2.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 10%; rejected.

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

## The result

**Rejected.** Run on 2003-08-01 to 2026-12-11, 5,879 daily periods. TLT starts in July 2002, and the gate needs a year of bars first. It is the family's fifth trial, so the deflated Sharpe ratio counts five. Each earlier member's record was rerun with five trials.

| Metric | Strategy, net |
| --- | --- |
| Return a year | +2.1% |
| Volatility | 3.3% |
| Sharpe ratio | +0.10 |
| Max drawdown | -9.6% |
| Time in market | 3.8% |
| Deflated Sharpe ratio | 0.000 (level 0.95, 5 trials) |

The benchmark is cash, which earned 1.8% a year. The rule held TLT on 222 days, about 9 a year. Its mean return on those days was +0.043%. It failed the deflated Sharpe ratio, StepM and the excess after costs and tax: after UK tax its mean excess over bills is -0.017% a period. The in-market test also failed: the in-market PSR is 0.71 against 0.95, and the exposure null's p-value is 0.35. So 222 random days in TLT would do as well about one time in three. Costs take 8% of its Sharpe ratio before costs, within the trading-speed limit.

**The thesis held in direction, and failed in size and in time.** The gate did choose the better release days. I made a rough check of my own from TLT's adjusted closes, the bill rate (DTB3) and the same calendar. It found 191 release days with the gate open and 372 with it closed. That is fewer than the harness's 222, because my check uses closing prices and plain standard deviations in place of the interpreter's own reads. On the days with the gate open, TLT's mean excess over bills was 0.063% (t = 0.87). On the days with the gate closed, it was 0.008% (t = 0.15). So the revision test passes: the days held earned more than the days left out, as a premium that grows with risk predicts. But the thesis expected 0.05% to 0.10% with a deflated Sharpe ratio that passes, and a t of 0.87 is far from that. By halves, the days held earned -0.030% in 2003–2012 (86 days) and 0.140% in 2013–2026 (105 days, t = 1.49). This is the same split that the parent and `ief-announcement-day` showed: nothing before 2013, and a premium after it. The volatility gate makes the later premium larger, but it does not make the earlier one appear. A premium that is there only in half of the sample is not yet a risk premium that the rule can rely on.

The revision did improve on the parent. The net Sharpe ratio rose from -0.00 to +0.10 and the drawdown fell from 17% to 10%, with fewer days in the market. But the deflated Sharpe ratio counts five trials, and +0.10 is far below its level.

**After the source.** The source's sample ends in December 1993 and the run starts in 2003, so all 5,879 periods are after it. The mean excess over bills after that date is +0.0013% a period before tax. The edge did not survive out of sample in a size that passes.

## What it had to do without

- **An implied rate volatility.** The gate reads TLT's own past volatility, which lags. An index of implied Treasury volatility, such as ICE's MOVE index, would show the risk that the market expects for the release itself. It is recorded under `wanted`.
- **The 30-year bond itself and TLT's quoted spread,** as in the parent. Both are recorded under `wanted`.
- **The release days as scheduled.** As in the parent: a Monday release is missed, and FRED's days include a few days with only revisions.
- **A source for the gate.** The unattended run read no new paper, so the volatility gate rests on the risk-return trade-off, not on a study of release days.

## Literature issues

- Jones, Lamont and Lumsdaine (1998): #1578, opened for `ief-announcement-day`.
- No new source was cited, so no new issue was opened.
