# Gold futures held only before scheduled FOMC statements

Draw `draw-1203204232`: a revise draw for `metals-pre-window-gold` (hourly, futures). It is the fifth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-pre-window-gold`

It held COMEX gold (`GC`) from 24 hours to 2 hours before each scheduled FOMC statement, CPI release and payroll release. It was rejected: its return before costs in the held hours was negative, and costs took 139% of its Sharpe ratio before costs. It made about 74 round trips in 2.4 years. Its slice table split the held hours by release:

- Before CPI releases, gold fell: −36 bp a release, `t = −1.83`, 28 releases.
- Before payroll releases, gold was flat: +4 bp a release, `t = +0.33`, 27 releases.
- Before FOMC statements, gold rose: +32 bp a meeting, `t = +1.01`, 19 meetings.

The family's fourth trial, `metals-pre-fomc`, kept the FOMC windows only, but it held gold, silver (`SI`) and copper (`HG`) in equal shares. Its costs passed the trading-speed check (28% of the Sharpe ratio before costs), but its excess over cash after costs and tax was zero. So that trial did not test gold by itself. Silver and copper carry wider spreads, and copper follows industrial demand more than US real rates.

## The claim

Gold earns a premium in the hours before scheduled FOMC statements. Hold `GC` alone from 24 hours to 2 hours before each scheduled FOMC statement, and bills at all other times. Then the mean excess over cash after costs and UK tax is above zero.

## The mechanism

Lucca and Moench find that US stocks rise in the 24 hours before scheduled FOMC announcements, and that no such drift comes before other macroeconomic news. Investors are paid to hold monetary-policy risk until it resolves. The investors who pay are those who cut exposure before the decision. Gold is a long-duration asset with no yield, priced off US real rates and the dollar, which the FOMC decision moves most directly of the three metals. So, if the drift is a premium for monetary-policy risk, gold is the metal most likely to share it. Elder, Miao and Ramchander find that gold futures react to US monetary and macroeconomic news within minutes.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. `docs/literature/pre-fomc-drift.md` holds its review. Its intraday sample ends on 2011-03-31, and it was published in 2015. It tests stocks, Treasuries and money-market futures. It does not test metals.
- Elder, J., Miao, H. and Ramchander, S. (2012). Impact of macroeconomic news on metal futures. *Journal of Banking & Finance* 36(1), 51–65 (#1112).
- The family's four runs, and `metals-pre-window-gold`'s slice table.

**A warning on selection.** I read `metals-pre-window-gold`'s slice table and `metals-pre-fomc`'s result before this thesis. The slice table already shows gold's return before costs in these 19 windows (+6.1% in total). So this trial is chosen in part from the family's own data, and its return before costs is mostly known. The open questions are the costs of `GC` alone, and the excess after costs, tax and the bills given up. The deflated Sharpe ratio counts this unit as the family's fifth trial for this reason.

## The exact rule

- **Hold:** `GC`, long, 100% of capital.
- **When:** from 24 hours before each scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`) to 2 hours before it, as `before(24) and not before(2)`.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 24`, `exit_hours: 2`. These are the values of `metals-pre-window-gold` and `metals-pre-fomc`, not tuned.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 19 windows in Yahoo's 2.4 years of hourly bars; a return before costs near the slice table's +6%; costs near a quarter of `metals-pre-window-gold`'s 9.1% of capital; and a mean excess over cash after costs and tax above zero.

Refuted if the mean excess over cash after costs and tax is at or below zero, or if costs take more than a third of the Sharpe ratio before costs. With 19 events and five trials in the family, a deflated Sharpe ratio at the level of 0.95 is unlikely even if the edge is real. So a positive excess with a low DSR is weak support, not proof.
