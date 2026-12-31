# Gold before FOMC statements, long or short by how it has moved with stocks

Draw `draw-1231172206`: a revise draw for `metals-pre-fomc-gold` (hourly, futures). It is the twelfth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-pre-fomc-gold`

It held COMEX gold futures (`GC`) from 24 hours to 2 hours before each scheduled FOMC statement. It was rejected, for two reasons:

- **Its record was short.** Yahoo keeps about 730 days of hourly futures bars, so it had about 20 statements. The family had already seen gold's gain on them when it chose the rule.
- **It was always long.** `gold-pre-fomc-gld` ran the same rule on 22 years of the SPDR Gold Shares fund (`GLD`), 176 statements. Before costs, gold made +0.058% in the hours before a statement and +0.037% in the same hours of other days. So the gain was mostly gold's own rise, not a premium for the FOMC.

The second failure points at the mechanism. The units assumed that gold bears the risk that the drift pays for. They never checked whether it did at the time. Gold sometimes moves with stocks and sometimes against them.

This revision keeps the window and the long record, and it lets the data known at each statement set the side. A rule that can be short also can't pass on gold's rise alone. The draw's market changes from futures to the fund, as in `gold-pre-fomc-gld`, because the futures have no long hourly record in this project (#1360).

## The claim

Before a scheduled FOMC statement, gold earns the stock market's drift with the sign of its own recent co-movement with stocks. Hold `GLD` long before the statement when it has lately moved with `SPY`, and short when it has lately moved against it. Then the mean excess over cash after costs and UK tax is above zero, over 2005 to 2026.

## The mechanism

Lucca and Moench (2015) find that US stocks rise in the 24 hours before scheduled FOMC statements. The usual reading is a premium for bearing a risk that the statement is about to resolve. An asset that moves with stocks bears some of that risk, and should earn some of the premium. An asset that moves against stocks insures against it, and its holders should pay the premium. Baur and Lucey (2010) find that gold is on average a hedge for stocks. So a rule that is always long mixes meetings where gold should earn the premium with meetings where it should pay it.

Two groups lose to the rule. Holders of stock-like gold who sell before the statement give up the premium. Holders of gold as insurance pay for it in the hours when it is worth most.

The case against it is strong, and it is stated here before the test:

- **The premium is small for gold.** In `pre-fomc-drift-hourly`, `SPY` made +52.8 bp a window from 2006 to March 2011, but only +11.7 bp after that. Gold's hourly beta to stocks is well below 1, so its share of the drift may be a few basis points. `gold-pre-fomc-gld` paid about 11 bp a meeting in costs.
- **The sign may not last.** The link of gold to stocks is weak, so its recent sign may say little about the next day.
- **A short in gold pays for gold's rise.** The fund rose over the sample, and a short also pays a borrow fee.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Its intraday sample ends on 2011-03-31. `docs/literature/pre-fomc-drift.md` reviews it. The backtest is split at that date. The source tests stocks, not gold.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? *The Financial Review* 45(2), 217–229. Its sample ends on 2005-11-30. `docs/literature/gold-hedge-or-safe-haven.md` reviews it, from summaries and not from the full text.
- The family's eleven runs.

**A warning on selection.** I read `gold-pre-fomc-gld`'s table before this thesis. It shows gold's mean before statements was −0.108% to March 2011 and +0.126% after. So I knew gold's unsigned returns by span. I did not compute how gold moved with stocks in either span, or look at any meeting's return beside it. The deflated Sharpe ratio counts this unit as the family's twelfth trial.

## What the dependency graph says

The GLD report (`docs/tickers/GLD.md`, `data_through: 2026-12-10`) says that the latest build has no usable edge into `GLD`. The macro calendar is not a member of the graph. The thesis uses no edge, and the spec names none.

## The exact rule

- **Hold:** `GLD` alone, on its Alpha Vantage hourly bars. `SPY` is read and not traded.
- **The side:** over the last 420 one-bar returns (60 sessions of 7 bars), take the share of bars on which `GLD` and `SPY` moved the same way, less the share on which they moved opposite ways. Long above 0, short below 0. A bar on which either is flat counts on neither side. Counting signs keeps a few large hours from setting the side.
- **When:** `before(24) and not before(2)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`), the window of `gold-pre-fomc-gld`. The fund is held from about 15:30 ET on the day before to 13:30 ET on the day, and never at the statement.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 24` and `exit_hours: 2`, unchanged from the family. `window: 420`, about a quarter, is this unit's own. It was set before any test, and no other value is tried.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 174 statements, a mix of long and short windows, and a gain before costs of a few basis points a meeting. Costs near 11 bp a meeting would then turn it negative. So a rejection is the likely result. The test is still worth its trial, because the sign separates a share in the drift from gold's own rise, which no unit in the family has done.

Refuted if the mean excess over cash after costs and tax is at or below zero. The mechanism itself is refuted if the mean signed return a meeting, before costs, is at or below zero, whatever the costs did. A `t` below 2 on that mean is no reliable evidence for it. The mechanism also says that both sides should gain before costs. A gain from the long side alone would again be gold's rise.
