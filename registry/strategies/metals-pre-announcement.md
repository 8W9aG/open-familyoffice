# Metal futures held only into scheduled CPI and payroll releases

Draw `draw-1202040057`: a revise draw for `metals-macro-announcement` (hourly, futures). It is a new trial in that family, and `metals-macro-announcement` stays published unchanged. This thesis was written before any test.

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
