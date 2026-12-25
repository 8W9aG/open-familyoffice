# Silver follows a large session of emerging-market stocks, hour by hour

## In brief

- **Claim:** after a large session of emerging-market stocks, silver moves the same way in the next hours.
- **Rule:** hold SLV on the side of an EEM session move beyond one standard deviation, for up to one session, and bills otherwise.
- **Result:** Sharpe -0.51 against SLV's +0.28 from 2006 to 2026, with a drawdown of 95% against 77%; rejected.

## Thesis

This unit revises `slv-follows-eem-hourly`, a new trial in its family. That unit held `SLV` long or short each hour with the sign of `EEM`'s return over the last 7 hourly bars. It was rejected (Sharpe -4.59 against SLV's +0.27). Its write-up found two faults:

1. **Turnover.** The sign of a rolling 7-bar return changes about once a session, so the rule turned over 0.27 of the book each bar. The cost of each flip, 3 to 5 bp a bar at the estimated spread, was more than the gross edge of about 1.4 bp a bar. The capital fell to ruin.
2. **Small moves carry no edge to trade.** Most of the flips came on small `EEM` moves, near 0, where the sign is mostly noise.

This revision addresses both. It takes a side only after a large `EEM` session, and it holds the side for at most one session. Otherwise it holds bills.

**Claim.** After a large move of emerging-market stocks (`EEM`) over the last session, silver (`SLV`) moves the same way in the next hours. A rule that holds `SLV` on the side of each large `EEM` session, and bills otherwise, earns more, after costs, than `SLV` bought and held.

**Mechanism.** The same as the parent's. Silver is half a precious metal and half an industrial input. `EEM` is a fast, liquid read of world growth and of the demand of emerging economies for industrial metals. If the silver market takes that news in more slowly than the stock market, silver catches up with a lag. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) show that such positive cross-autocorrelation gives about half the profit of a short-horizon strategy in US stocks. A large move carries more news than a small one, so the catch-up after it should be larger than the cost of a trade. The trader who loses is the one who trades silver at a price that hasn't yet taken in the news in stocks.

**Sources.**

- **The dependency graph's build as of 2020-01-01 (`all-2020-01-01`).** Its edge `yahoo-finance/EEM -> yahoo-finance/SLV` is a Granger edge on daily returns, at a lag of 1 day and a positive sign, with q 2.7e-04 (`registry/graphs/suggested-edges.json`). The build saw data up to 2020-01-01, and was published on that date. So the span from 2020-01-01 is out of sample. An edge is a hypothesis, not a result (`docs/soundness.md` O10).
- Lo and MacKinlay (1990), for the mechanism only.
- The parent's write-up, which found the edge before costs up to 2020 (gross Sharpe +0.83) and gone after it (+0.01). That finding is in this unit's hindsight: the revision is counted as a trial in the family.

**What the dependency graph says.** The same build has `SLV` predicted at a lag of 1 day, with a positive sign, by `EEM`, `QQQ` and `NQ=F`. The thesis agrees with these edges and rests on the `EEM` edge. No research report on `SLV` or `EEM` exists in `docs/tickers/`.

**The rule.** On Alpha Vantage's hourly bars (back to 2006), 7 bars to a regular session.

- Each hour, read `z`: `EEM`'s return over the last 7 bars (one session), over the standard deviation of its one-bar returns over the last 140 bars (20 sessions).
- A session's return has a standard deviation of about √7 ≈ 2.65 times that of one bar. So `z` above 2.65 is a session up by more than one standard deviation, and below -2.65 one down by more.
- Hold `SLV` long when `z` goes above 2.65, and keep it until `z` is at or below 0, or until 7 bars pass with no bar above 2.65. Short is the mirror image. This is `band(z, 2.65, 0, 7)` with `side: sign`.
- Otherwise hold three-month Treasury bills.
- `EEM` is only read (`reads`), never held. The benchmark is `SLV` bought and held.
- The lines are not tuned: one session standard deviation to open, the sign of the move to close, and one session to hold, the lag of the daily edge. This is one trial.

**Expected result.** Far less turnover than the parent, so a gross edge before 2020 that survives costs. The rule is out of the market in most hours, so it should have a smaller drawdown than `SLV`.

**What refutes it.** A Sharpe ratio not above `SLV`'s after costs over the full span. Or, after 2020-01-01 (the build's date), a mean excess return over `SLV` that is not above 0: then the edge did not hold out of sample.

## Result

**The test.** `uv run python scripts/backtest.py slv-follows-eem-shock-band-hourly`, on Alpha Vantage's hourly bars from 2006-05-26 to 2026-12-18 (36,184 bars). The record is `backtests/slv-follows-eem-shock-band-hourly.json`. This is one trial, the family's second. `--family` reran the parent, so its record counts two trials. Its verdict did not change.

**Verdict: rejected.** Net of costs, the rule lost 9.3% a year, with a Sharpe ratio of -0.36 and a drawdown of 92%. SLV bought and held earned 5.6% a year, with a Sharpe ratio of +0.28 and a drawdown of 77%. The deflated Sharpe ratio is 0.000. The in-market return is about 0, and the exposure null's p-value is 1.000.

**The revision did what it was for, but not enough.** The turnover fell from 0.27 of the book a bar to 0.115. The capital no longer spirals to ruin: the loss is 92%, not 100%. But the rule was in the market in 50% of the bars, more than the thesis expected. A session move beyond one standard deviation is common, and the band keeps the side until the session's return crosses 0. I recomputed the parts from the record's own returns, exposures and bills. The side in each bar is the sign that matches the net return to SLV's. The gross return counts bills in the bars out of the market. An hourly year has about 1,764 bars.

| Span | Gross, an in-market bar | Costs, a bar | Gross Sharpe | Net Sharpe | SLV's Sharpe |
| --- | --- | --- | --- | --- | --- |
| 2006 to 2019 (before the build) | +1.58 bp | 1.24 bp | +0.66 | -0.31 | +0.22 |
| 2020 to 2026 (after the build) | +0.51 bp | 0.70 bp | +0.22 | -0.25 | +0.51 |
| 2024 to 2026 (quoted spread) | -0.23 bp | 0.22 bp | +0.01 | -0.11 | +0.66 |
| All | +1.24 bp | 1.06 bp | +0.49 | -0.28 | +0.33 |

My net Sharpe ratios differ a little from the record's, which are of the return over bills.

- **Before 2020, the gross edge was there and the costs took it.** The gross Sharpe ratio was +0.66 against SLV's +0.20 to +0.22, close to the parent's +0.83. The costs were about 1.2 bp a bar, at the range estimate of the spread (8 to 36 bp) that SLV has before 2024 (#1175). That is in sample for the graph's build.
- **After 2020, the edge was smaller than SLV's own return, before costs.** A gross Sharpe ratio of +0.22 against SLV's +0.51. From 2024, where SLV has a quoted spread of 2 bp and the costs are small, the gross edge was 0.

**The thesis did not hold.** The net Sharpe ratio is below SLV's over the full span. The harness's `after the source` check agrees: after 2020-01-01, the mean excess over SLV was -0.015% a bar, below 0, with a Sharpe ratio of -0.25 against SLV's +0.52. Large EEM sessions do not carry an edge that the small ones lacked. The gross edge in an in-market bar (+1.24 bp) is about the parent's (+0.96 bp). So the size of the move does not select the hours in which silver catches up. The edge from the graph kept a part of its size after the build (a gross Sharpe ratio of +0.22, against the parent's +0.01), but too small a part to beat holding SLV. This matches `papers/graph-edges-out-of-time/`.

**What the unit had to do without.**

- **Quoted spreads before 2024.** With SLV's real spread of about 2 bp, the turnover of 0.115 a bar would cost about 0.1 to 0.2 bp a bar, not 1.2 bp. Then the rule would likely beat SLV before 2020, as the parent would have. It would still not beat SLV after 2020, where the gross edge is below SLV's.
- **The daily edge in its own form.** The grammar has no operator for the return of the last full session, so the rule reads a rolling 7-bar return each hour, as the parent did.

**Wanted data.** Recorded under `wanted` in the YAML: SLV's quoted spreads from 2006 to 2023. The impact is low, because the edge after 2020 was below SLV's own return before costs.

**Literature issues opened.** None. The mechanism cites Lo and MacKinlay (1990), which `docs/literature/contrarian-profits-overreaction.md` already covers. The main source is the repo's own dependency graph.
