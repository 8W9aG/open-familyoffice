# Silver follows emerging-market stocks, hour by hour

## In brief

- **Claim:** emerging-market stocks' last session predicts silver's next hour, with the same sign.
- **Rule:** each hour, hold SLV long when EEM rose over the last 7 hourly bars, and short when it fell.
- **Result:** Sharpe -7.12 against SLV's +0.26 from 2006 to 2026, with a drawdown of 100% against 77%; rejected.

## Thesis

**Claim.** The return of emerging-market stocks (`EEM`) over the last session predicts the return of silver (`SLV`) over the next hour, with the same sign. A rule that holds `SLV` long after an `EEM` rise and short after an `EEM` fall earns more, after costs, than `SLV` bought and held.

**Mechanism.** Silver is half a precious metal and half an industrial input (solar panels, electronics). Emerging-market stocks are a fast, liquid read of world growth and of risk appetite, and of the demand from China and other emerging economies for industrial metals. If the silver market takes that news in more slowly than the stock market, then silver catches up with a lag. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) show that such positive cross-autocorrelation, where one asset's return predicts another's, gives about half the profit of a short-horizon strategy in US stocks. The trader who loses is the one who holds or trades silver at a price that hasn't yet taken in the news in stocks.

**Sources.**

- **The dependency graph's build as of 2020-01-01 (`all-2020-01-01`).** Its edge `yahoo-finance/EEM -> yahoo-finance/SLV` is a Granger edge on daily returns, at a lag of 1 day and a positive sign, with q 2.7e-04 (`registry/graphs/suggested-edges.json`). The build saw only data up to 2020-01-01, and was published on that date. So the span from 2020-01-01 is out of sample. An edge is a hypothesis, not a result (`docs/soundness.md` O10): usable edges keep only part of their size after the build (`papers/graph-edges-out-of-time/`).
- Lo and MacKinlay (1990) for the mechanism only. It studies US stocks, not silver.

**What the dependency graph says.** The same build has `SLV` predicted at a lag of 1 day, with a positive sign, by three equity series: `EEM`, `QQQ` and `NQ=F`. So the edges agree with each other: a rise in stocks leads a rise in silver. This thesis rests on the `EEM` edge. No research report on `SLV` exists in `docs/tickers/` yet. All three are daily edges between funds that close at the same time (16:00 New York), so stale closing prices do not explain them.

**The rule.** The bars are Alpha Vantage's hourly bars (back to 2006), 7 bars to a regular session.

- Each hour, read `EEM`'s return over the last 7 bars, one session. The daily edge is at a lag of one day, so one session is the look-back. It is not tuned.
- Hold `SLV` long for the next bar when that return is above 0, and short when it is below 0.
- `EEM` is only read (`reads`), never held.
- The benchmark is `SLV` bought and held.
- No parameter is fitted. This is one trial.

**Expected result.** A Sharpe ratio above `SLV`'s buy-and-hold, with a smaller drawdown, since the rule is short in long falls of stocks. The edge is daily, and a rolling 7-bar return holds part of the current session, so some of the edge may be lost in this hourly form.

**What refutes it.** A Sharpe ratio not above `SLV`'s after costs over the full span. Or, after 2020-01-01 (the build's date), a mean excess return over `SLV` that is not above 0: then the edge did not hold out of sample.

## Result

**The test.** `uv run python scripts/backtest.py slv-follows-eem-hourly`, on Alpha Vantage's hourly bars from 2006-05-01 to 2026-12-11 (36,282 bars). The record is `backtests/slv-follows-eem-hourly.json`. This is one trial, with no parameter tried.

**Verdict: rejected.** Net of costs, the rule lost 83.3% a year, with a Sharpe ratio of -4.59 and a drawdown of 100%. SLV bought and held earned 5.1% a year, with a Sharpe ratio of +0.27 and a drawdown of 77%. The deflated Sharpe ratio is 0.000.

**The net figure is mostly costs, and then a spiral of ruin.** The gross edge is small, so read the parts apart. I recomputed them from the harness's own positions and SLV's hourly returns. An hourly year has about 1,764 bars.

| Span | Gross, a bar | Gross Sharpe | At SLV's 2 bp quoted spread | SLV's Sharpe |
| --- | --- | --- | --- | --- |
| 2006 to 2019 (before the build) | +1.44 bp | +0.83 | +0.62 | +0.20 |
| 2020 to 2026 (after the build) | +0.02 bp | +0.01 | -0.16 | +0.52 |
| All | +0.96 bp | +0.51 | +0.32 | +0.32 |

- **Before 2024, the spread is an estimate.** SLV's ticker gives a quoted spread of 2 bp only from 2024-01-01. Before that, the harness estimates each month's spread from the bars' ranges (`spreads.py`), at about 8 to 36 bp. The rule turns over 0.27 of the book each bar, because the sign of a rolling 7-bar return changes about once a session. So the estimated spread costs 3 to 5 bp a bar, more than the gross edge of about 1.4 bp. The capital falls.
- **From 2020, the minimum fee takes the rest.** By 2020 the capital is a few hundred dollars. The broker's minimum fee for each order is then a large share of each fill, and the cost drag is about 27 bp a bar until 2026. The capital ends at about 0. This part of the loss comes from the ruin, not from the signal.
- **The harness holds the signal one bar later than a simple reading.** Its positions match the sign of EEM's 7-bar return two bars before the bar that they earn, not one bar (97% of bars in 2010). The harness lags hourly bars by one bar before the rule can read them (`backfill`). Gross returns at a lag of 1, 2 or 3 bars are each about +1 bp a bar over the full span, so this lag does not change the conclusion.

**The thesis did not hold.** Before the graph's build, the edge was there before costs: a gross Sharpe ratio of +0.83 against SLV's +0.20. That is in sample for the build, which found the edge on data up to 2020-01-01. After the build, the gross return was 0.02 bp a bar, a Sharpe ratio of +0.01, against SLV's +0.52. So the edge did not hold out of sample, even before costs. That refutes the thesis on its own terms. The harness's `after the source` check agrees: the mean excess over SLV after 2020-01-01 is -0.26% a bar, below 0. This matches `papers/graph-edges-out-of-time/`: a usable edge keeps only part of its size after the build, and here it kept none.

**What the unit had to do without.**

- **Quoted spreads before 2024.** The range estimate is mostly volatility on hourly bars (#1175). With SLV's real spread of about 2 bp, the rule would have beaten SLV before 2020 (Sharpe +0.62 against +0.20), but not after.
- **The daily edge in its own form.** The edge links yesterday's EEM return to today's SLV return. The grammar has no operator for "the bars since the session opened", so the rule reads a rolling 7-bar return each hour, and not the last full session. The rolling form trades about once a session. A daily form would trade less, but it is a different unit at a daily horizon.

**Wanted data.** Recorded under `wanted` in the YAML: SLV's quoted spreads from 2006 to 2023. The impact is low, because the edge was gone after 2020 before costs.

**Literature issues opened.** None. The mechanism cites Lo and MacKinlay (1990), which `docs/literature/contrarian-profits-overreaction.md` already covers. The main source is the repo's own dependency graph.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 5 of 36,317 hourly periods change by more than 0.02 points, and the largest change is 0.62 points. The Sharpe ratio goes from −7.115 to −7.116, the return a year stays −95.0%, and the largest drawdown stays 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
