# Crude oil futures on the side of a breakout from the 09:00 price, until the settlement

Draw `draw-1226192629`: an explore draw (`strategies`, `futures`, `hourly`). It suggested the tickers `6E`, `MGC`, `HE`, `CT` and `PL`. This unit uses none of them. It trades `CL`, because the repo's literature has an intraday rule that was tested on crude oil futures, and no unit tests it. This thesis is committed before any test.

## In brief

- **Claim:** When crude oil moves far from its 09:00 New York price, the move goes on until the 14:30 settlement.
- **Rule:** Hold CL on the side of a move of over two hourly standard deviations since 09:00, until 15:00, else bills.
- **Result:** Return −30.8% a year against bills' +4.2% from 2024 to 2026, Sharpe −3.13, with a drawdown of 59%; rejected.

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

## The test

`uv run python scripts/backtest.py crude-opening-range-breakout-hourly`, on Yahoo's hourly bars of `CL=F`, with the harness's range-estimated spread. The record covers 13,396 periods, from 2024-08-12 to 2026-12-24. There was one run, so the ledger has one trial.

## The result

**Rejected.** From `backtests/crude-opening-range-breakout-hourly.json`: a return of −30.8% a year against bills' +4.2%, a Sharpe ratio of −3.13 and a drawdown of 59.2%. The deflated Sharpe ratio is 0.000 against the level of 0.95, StepM doesn't reject zero, and the drawdown is over the cap of 50%. These returns are net of costs and before tax, because the tax rules here don't cover short positions. The book held a position in 956 hours, 7.1% of the periods, in 359 spells.

**The thesis did not hold.** Both results that it named as refutations came: the net Sharpe ratio is not above 0, and the mean return of the held hours before costs is not above 0. A position on fewer than half of the days was also expected, but the rule traded on about 360 of 594.

**There is no edge before costs.** I computed these returns outside the harness, from the same adjusted bars. That script held a position in 952 hours, and each is one of the record's 956. The splits below were chosen after the test, so they describe it and are not evidence for a new rule.

| Held hours | Count | Mean, before costs | t |
| --- | --- | --- | --- |
| All | 952 | −2.95 bp | −1.42 |
| Long | 448 | −2.78 bp | −0.86 |
| Short | 504 | −3.09 bp | −1.16 |
| Wednesdays, the usual day of the EIA's report | 183 | −4.56 bp | −0.80 |
| Other days | 769 | −2.56 bp | −1.17 |

- **The sign is wrong on both sides, but not by a margin that can be told from zero.** Summed by day, the mean is −7.79 bp over 360 days, with `t` −1.44, and 41% of the days gain. So the sample shows no continuation, and it doesn't show a reversal either.
- **Costs do most of the damage.** The record's mean held hour is −9.91 bp over bills. So costs took about 7 bp a held hour, or 18 bp a round trip. The spread is estimated from hourly ranges, which is mostly volatility (#1175). One tick of `CL` is USD 0.01 a barrel, 1.4 bp at USD 70, so the true cost is probably much lower. A lower cost can't save a rule whose return before costs is below zero.

**After the source's date:** all of the data is after 2011-01-26, so the whole record is out of sample for Holmberg, Lönnbark and Lundström (2013). The `after the source` check fails: its Sharpe ratio is −2.81, and the mean excess over bills is −0.007% a period. The positive returns that they report did not carry over to this rule and these years. The result agrees with this repo's paper, where breakouts confirmed at a bar's close earned about nothing on stock index futures.

## What it had to do without

- **An entry at the breakout.** The source enters when the price crosses the line. This rule sees the break at an hour's close, and fills an hour later. A move that ends within an hour or two of the break is lost. So this result is about what is left after that delay, and it doesn't refute the source's own rule.
- **The source's thresholds.** The repo's page has none, because the paper is behind a paywall. The line of 2 is this unit's choice.
- **Long hourly bars.** Yahoo keeps about 730 days. The YAML lists the wanted dataset, Databento's CME bars.
- **A quoted spread.** The registry has none for `CL`.
- **Complete sessions.** In 6 of the 952 hours, a missing afternoon bar, as on an early close, made the position last into the evening. And 16 of the hours have no 08:00 bar on their day, so an earlier bar gave the open. Without those 16, the mean is −2.89 bp, with `t` −1.38.

## Literature

No literature issue was opened. The source has its page in `docs/literature/`. This run was unattended and read no external source.
