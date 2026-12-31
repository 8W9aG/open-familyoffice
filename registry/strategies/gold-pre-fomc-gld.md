# Gold held only before scheduled FOMC statements, on 22 years of hourly fund bars

Draw `draw-1230234239`: a revise draw for `metals-pre-window-gold` (hourly, futures). It is the eleventh trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Gold earns a premium in the day before scheduled FOMC statements, on a record eight times as long as the futures gave.
- **Rule:** Hold GLD from 15:30 ET on the day before each scheduled FOMC statement to 13:30 ET on its day, else bills.
- **Result:** Sharpe -0.16 and +1.41% a year, against bills' +1.85% a year, from 2004 to 2026, with a drawdown of 10%; rejected.

## What failed in `metals-pre-window-gold`

It held COMEX gold futures (`GC`) from 24 hours to 2 hours before each FOMC statement, CPI release and payroll release. It was rejected, for three reasons:

- **Two of its three legs paid nothing.** Before costs, gold made +0.32% a meeting before 19 FOMC statements (`t = +1.01`), +0.04% before payrolls, and −0.36% before CPI.
- **Its costs were high.** 74 round trips in a future whose spread is a range estimate cost 9.1% of capital.
- **Its record was short.** Yahoo keeps about 730 days of hourly futures bars. 19 meetings can't tell a premium from noise.

`metals-pre-fomc-gold` answered the first two. It kept the FOMC leg alone, on the same futures. It made +5.9% a year against bills' +4.2%, with a deflated Sharpe ratio far below the level. Its write-up says why that is weak: the FOMC leg's gain was already visible in the slices above when the leg was chosen, and "only a new sample can" add independent evidence.

This revision brings that new sample. It holds the SPDR Gold Shares fund (`GLD`), whose hourly bars come from Alpha Vantage back to November 2004. That gives about 176 scheduled statements in place of 20. `gold-fomc-statement-gld` made the same change for the hours across the statement. No unit has made it for the hours before the statement. So the draw's market changes from futures to the fund: the futures have no long hourly record in this project (#1360).

## The claim

Gold earns a premium in the day before a scheduled FOMC statement. Hold `GLD` from the last half hour of the session before each scheduled FOMC statement to half an hour before the statement, and bills at all other times. Then the mean excess over cash after costs and UK tax is above zero, over 2004 to 2026.

## The mechanism

Lucca and Moench (2015) find that US stocks rose about 0.49% in the 24 hours before each scheduled FOMC statement. The usual reading is a premium for holding a risk that the statement is about to resolve. The FOMC moves gold through US real rates and the dollar, so a holder of gold also bears that risk. Traders who cut their exposure before the statement sell to that holder. They lose to the rule: they give up the premium in return for a smaller position at the news.

The case against it is strong, and it is stated here before the test:

- Lucca and Moench find no such drift in Treasuries or money-market futures. Gold moves more with bonds than with stocks.
- Gold is often a hedge. An asset that hedges the risk should earn a negative premium.
- The premium in stocks has weakened since the source's sample (`docs/literature/pre-fomc-drift.md`).

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Its intraday sample ends on 2011-03-31. `docs/literature/pre-fomc-drift.md` reviews it. The backtest is split at the sample's end: about 6 years before it and 15 after it. The source tests stocks, not gold.
- The family's ten runs. Every trial saw some of the span from July 2024 to December 2026, and the FOMC leg was chosen on it. So that span is not evidence for this unit. `gold-fomc-statement-gld` read `GLD`'s bars from 2004, but only in the hours across the statement. So for the hours before the statement, the years from 2004 to July 2024 are new to the family.

## What the dependency graph says

The GLD report (`docs/tickers/GLD.md`, `data_through: 2026-12-10`) says that the latest build has no usable edge into `GLD`. The macro calendar is not a member of the graph. The thesis uses no edge, and the spec names none.

## The exact rule

- **Hold:** `GLD` alone, long, on its Alpha Vantage hourly bars. The bars are stamped at their start: 09:30, 10:30, and so on, to 15:30 ET.
- **When:** `before(24) and not before(2)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`). The statement is at 14:15 ET to 2012 and at 14:00 from 2013. A decision at a bar's stamp holds the next bar. The decisions at 14:30 and 15:30 ET on the day before, and at 09:30, 10:30 and 11:30 ET on the day, are true. So the fund is held from about 15:30 ET on the day before to 13:30 ET on the day. It is held over one night, and it is never held at the statement.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 24`, `exit_hours: 2`. These are the values of `metals-pre-window-gold` and `metals-pre-fomc-gold`, unchanged.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 176 statements, a mean gross exposure of about 2% to 3%, a positive mean return a meeting before costs, and costs of about 0.1% a meeting.

Refuted if the mean excess over cash after costs and tax is at or below zero. Also refuted if the mean return a meeting, net of costs, is at or below zero over the meetings before 2024-07-11. Those are the ones that no trial had seen, and a gain that comes only from the later ones would be the gain that chose the rule. A `t` below 2 on the mean over all meetings means no reliable premium. With 11 trials in the family, a deflated Sharpe ratio of 0.95 is unlikely even if a small premium is real.

## The result

The test: `scripts/backtest.py gold-pre-fomc-gld`, on `GLD`'s hourly bars from Alpha Vantage from 2004-11-18 to 2026-12-29 (38,901 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the issuer's 1 bp spread from 2024 and the range estimate before it. The figures in the table are net of costs and before UK tax. The family's other ten units were run again, each as of its own record's time, so that each record counts 11 trials. All ten stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 11 trials. StepM does not reject a zero alpha. The excess after costs and tax fails: the monthly Sharpe ratio over bills is 0.14 below the benchmark's, with a one-sided p of 0.81. The look-ahead oracle and the position check pass. The unit is not a pool candidate: over its 880 held hours the null p-value is 0.87.

| Metric | This unit, net (trial 11) | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +36.3% | +50.0% |
| A year | +1.4% | +1.9% |
| Volatility | 2.6% | 0.2% |
| Sharpe ratio | −0.16 | |
| Max drawdown | −10.3% | 0.0% |
| Mean gross exposure | 2.3% | |
| Costs, a share of capital | 19.4% | |

**Each meeting.** The rule held the fund over 176 scheduled statements, for five bars each: the last bar of the day before and the first four of the day. The net column is the return over bills, with the exit's cost, which the record books on the next bar. The column before costs comes from the fund's raw closes, apart from the harness, and has no bill rate taken off.

| Span | Meetings | Mean, before costs | `t` | Mean over bills, net | `t` | Made money, net |
| --- | --- | --- | --- | --- | --- | --- |
| All, 2004 to 2026 | 176 | +0.058% | 0.95 | −0.051% | −0.83 | 82 |
| To the source's sample end (2011-03-31) | 51 | −0.108% | −0.81 | −0.271% | −2.04 | 21 |
| After it | 125 | +0.126% | 1.90 | +0.039% | 0.58 | 61 |
| Not seen by the family (to 2024-07-10) | 156 | +0.054% | 0.87 | −0.065% | −1.05 | 72 |
| Seen by the family (from 2024-07-11) | 20 | +0.092% | 0.37 | +0.060% | 0.24 | 10 |

**The thesis did not hold.** Both of its refutation tests came true. The mean excess over cash after costs and tax is below zero. The mean a meeting, net, is below zero over the 156 meetings that no trial had seen. The family's one gain, in `metals-pre-fomc-gold`, came from the 20 meetings on which the FOMC leg was chosen. It does not carry over to the years before them.

**Gold's day before a statement is close to an ordinary day.** Before costs, the same hours on the 5,385 other days made a mean of +0.037%. The 176 days before a statement made +0.058%. The gap of 0.02% a meeting is far inside the noise of 0.06%. So most of the small gain before costs is gold's own rise over the sample, not a premium for the FOMC.

**After the source.** Lucca and Moench's sample ends on 2011-03-31. The harness reports a Sharpe ratio before tax of +0.03 to that date and +0.87 after it, against bills' +12.51 and +10.57, with a mean excess near zero after it. In the years when the source found its drift in stocks, gold lost before statements. Gold's better years came later, when the drift in stocks had weakened. That is the opposite of what one shared premium would show. The later span's `t` of 1.90 before costs is one of several cuts, so it is not evidence.

**What the costs did.** They were about 0.11% a meeting, near the 0.1% expected, and larger than the mean before costs. Much of that is the range estimate before 2024. From 2024, at the quoted 1 bp, the 24 meetings made +0.13% net (`t = 0.61`). A lower cost in the earlier years would lift the mean towards +0.058% at most, still with a `t` below 1. So the costs do not decide the result.

**What the family shows now.** Eleven trials have held the metals before, across and after scheduled news. None passes. The two with a long record cover the hours before the statement and the hours across it, and neither finds a premium in gold. The case for buying years of futures bars to test this idea again is now weaker.

## What it did without

- **The futures themselves.** `GLD` stands for `GC`. It trades only in the regular session, so the window starts at 15:30 ET in place of 14:00, and the night is one jump. It has the fund's fee of 0.40% a year.
- **A quoted spread before 2024.** The range estimate may overstate the cost of a fill in those years.
- **A clean set of bars.** The data-quality check flags 51 suspect moves in the 38,903 bars.

The dataset that would make it a test of the futures is multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML.

## Literature issues opened

None new. `docs/literature/pre-fomc-drift.md` reviews Lucca and Moench (2015).
