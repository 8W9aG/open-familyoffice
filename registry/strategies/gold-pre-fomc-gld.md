# Gold held only before scheduled FOMC statements, on 22 years of hourly fund bars

Draw `draw-1230234239`: a revise draw for `metals-pre-window-gold` (hourly, futures). It is the eleventh trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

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
