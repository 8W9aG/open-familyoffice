# Metal futures held only before scheduled FOMC statements

Draw `draw-1203142131`: a revise draw for `metals-pre-announcement` (hourly, futures). It is a new trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-pre-announcement`

It held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) in equal shares from 12 hours before to 1 hour after each scheduled US CPI (`release.10`) and Employment Situation (`release.50`) release. It was rejected. Its return before costs was positive, but costs took about 90% of its Sharpe ratio before costs, and its mean excess over cash after costs was below zero. The costs did not fall when the held hours halved, because each release still needed one entry and one exit: about 54 round trips in 2.4 years.

The family's third trial, `metals-pre-window-gold`, held gold alone before FOMC, CPI and payroll releases. Its slice table shows the hours before CPI releases lost money (−36 bp a release, `t = −1.83`), and the hours before FOMC statements made money (+32 bp a meeting, `t = +1.01`, 19 meetings).

## The claim

The pre-announcement premium in the metals comes before scheduled FOMC statements, not before CPI or payroll releases. Hold `GC`, `SI` and `HG` only in the 24 hours before each scheduled FOMC statement, and their mean return in the held hours is positive after costs. With about 8 windows a year in place of about 24, costs fall to about a third of `metals-pre-announcement`'s.

## The mechanism

Lucca and Moench find that US stocks rise in the 24 hours before scheduled FOMC announcements, and that no such drift comes before other macroeconomic news. Investors are paid to hold a monetary-policy risk until it resolves, and the ones who pay are those who cut exposure before the decision. Gold, silver and copper are priced off the dollar, real rates and growth, which the FOMC decision moves. So, if the drift is a premium for monetary-policy risk, the metals can share it.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1). `docs/literature/pre-fomc-drift.md` holds its review. Its intraday sample ends in March 2011 (2011-03-31, as `pre-fomc-drift` records it), and it was published in 2015. The source tests stocks, Treasuries and money-market futures. It does not test metals.
- Savor, P. and Wilson, M. (2013), as `metals-pre-announcement` cites it. #1111 holds its review.
- The family's three runs and `metals-pre-window-gold`'s slice table.

**A warning on selection.** The choice of FOMC statements over CPI and payrolls rests on Lucca and Moench. But `metals-pre-window-gold`'s slice table, which I read before this thesis, also favours it. So this trial is in part chosen from the family's own data. The deflated Sharpe ratio counts it as the family's fourth trial for that reason.

## The exact rule

- **Hold:** `GC`, `SI` and `HG` in equal shares, long.
- **When:** from 24 hours before each scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`) to 2 hours before it, as `before(24) and not before(2)`. This is Lucca and Moench's window from 14:00 ET on the day before, ended before the statement's bar, as in `metals-pre-window-gold` and `fomc-pre-window-tlt`.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 24`, `exit_hours: 2`.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 19 windows over Yahoo's 2.4 years of hourly bars; a positive mean return in the held hours before costs; costs near a third of `metals-pre-announcement`'s 9.5% of capital; and a positive mean excess over cash after costs and UK tax.

Refuted if the mean excess over cash after costs and tax is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. With 19 events, a DSR at the level is unlikely even when the edge is real, so a positive excess with a low DSR is weak support, not proof.
