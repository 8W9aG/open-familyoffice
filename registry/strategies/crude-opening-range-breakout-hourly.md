# Crude oil futures on the side of a breakout from the 09:00 price, until the settlement

Draw `draw-1226192629`: an explore draw (`strategies`, `futures`, `hourly`). It suggested the tickers `6E`, `MGC`, `HE`, `CT` and `PL`. This unit uses none of them. It trades `CL`, because the repo's literature has an intraday rule that was tested on crude oil futures, and no unit tests it. This thesis is committed before any test.

## The claim

When WTI crude futures (`CL`) move far from their price at 09:00 New York time, the move goes on until the settlement at 14:30. So a position on the side of the first large move, closed the same afternoon, earns more than bills after costs.

## The mechanism

The breakout is a sign that news is reaching the price, or that a large order is being worked. Traders who watch the day session react at different speeds, so the first hours can underreact. Stop orders and trend followers then trade the same way. The losers are the traders who fade the first move, and hedgers who must trade in the day session whatever the price.

The mechanism is weak. The source shows that returns after a breakout were positive, not why. The rule is also public since 2013, and crude is one of the most liquid futures, so the edge may be gone.

## The sources

- Holmberg, Lönnbark and Lundström (2013), [`docs/literature/opening-range-breakout-holmberg.md`](../../docs/literature/opening-range-breakout-holmberg.md). On daily bars of US crude futures from 30 March 1983 to 26 January 2011, they enter when the price crosses a volatility-scaled line above or below the open, and close at the day's end. They report positive returns, which come mostly from volatile periods. The repo's page was written from abstracts and excerpts, not from the full paper, so the paper's exact thresholds aren't known here. The sample ends on 2011-01-26, and the paper was published in 2013.
- `papers/opening-range-breakout/README.md` (this repo): breakouts on `SPY`, `QQQ`, `ES=F` and `NQ=F`. Entries confirmed at a bar's close, as here, earned about nothing (Sharpe ratios of −0.087 and 0.062). So the prior is poor.

## Related units

- `energy-futures-intraday-momentum` holds `CL`, `HO` and `NG` for one hour at the settlement, by the sign of the whole day's move. It was rejected, also before costs. This rule differs: it acts only after a large move, reads the move from 09:00, and can hold for four hours.
- `crude-eia-report-drift-hourly` follows `CL` after the weekly EIA report, and was rejected. Some of this rule's breakouts will be that report's, on Wednesdays.

## What the dependency graph says

`docs/tickers/CL.md` (`data_through: 2026-12-15`) says that the latest build has no usable edge for `CL`, and `registry/graphs/suggested-edges.json` holds none. The rule uses no edge. The report also finds almost no autocorrelation in `CL`'s daily returns, and it doesn't suggest this rule. I read parts of it before writing this thesis.

## The exact rule

- **Ticker:** `CL`, Yahoo's hourly bars of the front month, as the harness adjusts them for rolls.
- **The open:** the price at 09:00 New York time, the close of the 08:00 bar. It is when the old pit session opened.
- **The line:** 2 standard deviations of the one-hour returns over the 460 bars to 09:00, about 20 sessions of 23 bars.
- **Signal:** at 10:00, 11:00, 12:00 and 13:00, read the hourly closes since 09:00. The up side is broken when the highest is more than the line above the open. The down side is broken when the lowest is more than the line below it.
- **Position:** long when only the up side is broken, short when only the down side is, and bills when neither or both are. So a break of the other side closes the position.
- **Timing:** the harness fills one bar after the newest close that it reads. So a break seen at 10:00 enters at 11:00. The last decision, at 13:00, holds until 15:00, the first close after the settlement. Then the book is flat.
- **Parameters:** a line of `2`, a `window` of 460 bars, and the four hours. None was tuned, and no other value is tried. This is the first trial of a new family.
- **Benchmark:** bills, because the rule is long and short alike and is flat most of the day.
- **Costs:** the harness's, with the spread estimated from hourly ranges (#1175).

## The result expected, and what refutes it

- **Expected:** a position on fewer than half of the days, and a small positive mean return in the held hours before costs.
- **Refuted** if the net Sharpe ratio is not above 0, or if the mean return of the held hours before costs is not above 0.
- Yahoo keeps about 730 days of hourly bars, too few for a small edge to pass the deflated Sharpe ratio (#1360). So a failure of that check alone would not refute the claim.
