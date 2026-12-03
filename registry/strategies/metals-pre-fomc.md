# Metal futures held only before scheduled FOMC statements

Draw `draw-1203142131`: a revise draw for `metals-pre-announcement` (hourly, futures). It is a new trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Metal futures earn a premium in the hours before scheduled FOMC statements, not before CPI or payrolls.
- **Rule:** Hold GC, SI and HG from 24 hours to 2 hours before each scheduled FOMC statement, else bills.
- **Result:** Sharpe +0.02 and +4.2% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 4%; rejected.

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

## The result

The test: `scripts/backtest.py metals-pre-fomc`, on Yahoo's hourly continuous futures from 2024-07-11 to 2026-12-03 (13,717 periods), with idle cash at the three-month bill rate and UK tax. The family's other three units were run again with it, so that each record counts 4 trials. All three stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.254 against the level 0.95, over 4 trials. StepM does not reject a zero alpha. The mean excess over cash after costs and tax rounds to zero (−0.000000 a period), so the excess check fails.

| Metric | This revision, net | Cash |
| --- | --- | --- |
| Total | +10.40% | +10.39% |
| A year | +4.2% | +4.2% |
| Volatility | 3.3% | 0.2% |
| Sharpe ratio | +0.02 | |
| Max drawdown | −4.2% | 0.0% |
| Mean gross exposure | 2.9% | |
| Costs, a share of capital | 3.8% | |
| Costs' share of the Sharpe ratio | 28% | |

**The thesis did not hold.** Its refutation was a mean excess over cash at or below zero, or a DSR under the level. Both apply: after costs and tax, the metals' 19 pre-FOMC windows made almost exactly what bills would have made in those hours.

**The cost part of the claim held.** Costs fell from `metals-pre-announcement`'s 9.5% of capital to 3.8%, near the third that the thesis expected, and they now take 28% of the Sharpe ratio before costs, within Carver's limit of a third. It is the family's first trial whose costs pass the trading-speed check. So the costs are no longer the reason it fails. The return before costs in the held hours is too small.

**After the source.** Lucca and Moench's sample ends on 2011-03-31, so the whole run is after the source. Over it the mean excess is +0.00000009 a period before tax: no measurable drift in the metals. The source never tested metals, and it found no drift in Treasuries or money-market futures, so the absence here is in line with it.

With only 19 FOMC windows in 2.4 years, the test has little power. A pre-FOMC drift of the size that `metals-pre-window-gold`'s slice table showed for gold (+32 bp a meeting) could not be told apart from noise in this sample. In the three metals together, it did not appear.

## What it did without

- **A long intraday record.** About 2.4 years of hourly bars, 19 FOMC statements. Lucca and Moench used 131.
- **Quoted spreads for futures.** GC, SI and HG are still on the range estimate (#1175).
- **Adjusted futures.** The returns include roll jumps (#464).

The dataset that would help most, multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), is already under `wanted` in `metals-pre-window-gold`, and is added here too.

## Literature issues opened

None new. `docs/literature/pre-fomc-drift.md` reviews Lucca and Moench (2015), and #1111 holds Savor and Wilson (2013).
