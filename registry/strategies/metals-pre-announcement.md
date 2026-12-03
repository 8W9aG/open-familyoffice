# Metal futures held only into scheduled CPI and payroll releases

Draw `draw-1202040057`: a revise draw for `metals-macro-announcement` (hourly, futures). It is a new trial in that family, and `metals-macro-announcement` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The announcement premium is earned up to the release, not after it.
- **Rule:** Hold GC, SI and HG from 12 hours before to 1 hour after each CPI or payroll release, else bills.
- **Result:** Sharpe -0.58 and +0.4% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 7%; rejected.

## What failed in `metals-macro-announcement`

It held GC, SI and HG from 12 hours before to 12 hours after each scheduled US CPI and Employment Situation release. It was rejected: a DSR of 0.284, −3.1% a year against cash's +4.2%, and costs at 330% of its Sharpe ratio before costs. Across its 54 windows the metals lost 10.22 bp on average before costs, and made all their gains outside the windows.

## The claim

An announcement premium is pay for bearing the risk of the news. That risk is resolved at the release, so the premium is earned up to it, not after. Holding 12 hours after the release adds exposure and costs with no premium. So hold the metals only from 12 hours before the release to 1 hour after, and the mean return in the held hours turns positive.

## The mechanism

Savor and Wilson find that the market's return on announcement days is high because investors are paid to hold through a scheduled risk. Lucca and Moench find the US equity premium before FOMC meetings comes in the hours before the decision. In both, the reward is for holding until the news, and after it the price has adjusted. The ones who pay the premium are those who hedge or sell before the release to avoid its risk.

## The sources

- Savor, P. and Wilson, M. (2013). How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements. *Journal of Financial and Quantitative Analysis*. #1111 holds its review.
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift, as `pre-fomc-drift` cites it.
- Elder, Miao and Ramchander (2012). #1112 holds its review.
- `metals-macro-announcement`'s run and its slice table.

## The exact rule

`metals-macro-announcement`'s rule with one value changed: `trail_hours: 1` in place of 12. The grammar requires a window of at least an hour, so the position closes in the hour after the release bar. Everything else is the same: GC, SI and HG in equal shares; hourly; `lead_hours: 12` before each CPI (`release.10`) and Employment Situation (`release.50`) release; bills otherwise; benchmark cash. The rule's shape is unchanged, so it is a trial in the same family.

## The result expected, and what refutes it

Expected: a positive mean return in the held hours before costs, and costs about half of the earlier run's, with roughly half the exposure.

Refuted if the mean excess over cash after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The earlier run's slices don't separate the hours before a release from those after it, so this is untested ground. A loss before costs here would mean the metals' losses came in the hours before the releases too.

## The result

The test: `scripts/backtest.py metals-pre-announcement`, on Yahoo's hourly continuous futures from 2024-07-11 to 2026-12-02 (13,747 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.543 against the level 0.95, over 1 trial in its family's ledger here. The mean excess over cash is negative.

| Metric | This revision, net | `metals-macro-announcement`, net | Cash |
| --- | --- | --- | --- |
| Total | +0.6% | −7.3% | +10.4% |
| A year | +0.2% | −3.1% | +4.2% |
| Volatility | 6.0% | 7.8% | 0.2% |
| Sharpe ratio | +0.07 | −0.37 | |
| Max drawdown | −7.0% | −13.0% | 0.0% |
| Mean gross exposure | 4.9% | 8.2% | |
| Costs, a share of capital | 9.5% | 9.8% | |
| Costs' share of the Sharpe ratio | 90% | 330% | |

**The thesis did not hold, but its direction did.** Its refutation was a mean excess over cash at or below zero, or a DSR under the level, and both apply. But the return before costs turned positive: costs take 90% of a positive Sharpe ratio, where the earlier run lost money before costs. So dropping the 12 hours after each release removed most of the losing hours, as the claim said.

**My expectation on costs was wrong.** The thesis expected costs to halve. They fell only from 9.8% to 9.5% of capital, because the rule makes the same entries and exits around each release. Only the hours held halved. The costs are the futures' range-estimated spreads (#1175 found the range estimator measures volatility, not spread) and Yahoo's roll jumps (#464). With 54 windows over 2.4 years, the sample has little power either way.

## What it did without

- **A long intraday record.** About 2.4 years of hourly bars, 54 releases.
- **Quoted spreads for futures.** GC, SI and HG are still on the range estimate (#1175).
- **Adjusted futures.** The returns include roll jumps (#464).

## Literature issues opened

None new. #1111 (Savor & Wilson 2013) and #1112 (Elder, Miao & Ramchander 2012) hold the reviews.
