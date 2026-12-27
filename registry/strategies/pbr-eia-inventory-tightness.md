# PBR conditioned on EIA crude inventory tightness

## In brief

- **Claim:** Falling U.S. crude inventories signal tight supply and higher convenience yield for `PBR` (Gorton, Hayashi, and Rouwenhorst, 2013).
- **Rule:** Weekly hold `PBR` (25% vol target) when EIA `wpsr.crude` stocks fell over 13 releases and `PBR` 126d return > 0; else T-bills.
- **Result:** 2001–2026 (6,505d): +4.43%/yr, Sharpe +0.246, DSR 0.894, max DD -52.0% vs. B&H +9.55%/yr, Sharpe +0.394; rejected.

## Thesis

Under the Theory of Storage (`docs/literature/commodity-futures-fundamentals.md`), falling physical crude inventories raise convenience yield and commodity risk premia, supporting upstream producer cash flows.

## Test

Each week the rule checks whether point-in-time EIA commercial crude stocks declined over 13 weekly releases and `PBR`'s trailing 126-day return is positive, scaling `PBR` to 25% volatility and holding Treasury bills otherwise.

## Findings

Physical inventory gating outperformed CFTC positioning (`pbr-cot-crude-positioning`, Sharpe +0.030) and cut post-2011 max drawdown from -90.5% to -42.0% at 14.29% volatility. However, sitting in cash 74.8% of the time (16.0% mean gross exposure) left net Sharpe (+0.151, DSR 0.722) below buy-and-hold (+0.298, `exposure null p = 0.520`).

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2011-11-08 to 2026-12-22 | 2001-02-13 to 2026-12-24 |
| Return a year, net | +2.88% | +4.60% |
| Sharpe ratio, net | +0.148 | +0.256 |
| Maximum drawdown | -42.1% | -51.9% |
| Benchmark's return a year | +4.08% | +9.55% |
| Benchmark's Sharpe ratio | +0.299 | +0.394 |
| Time in market | 25.2% | 26.1% |
| Deflated Sharpe ratio | 0.718 | 0.904 |

The verdict does not change. The checks whose result changed: maximum drawdown (passed before, fails now).

## Rerun with the values as first published (2026-12-27, #1502)

EIA's crude stocks counted the oil on producers' leases until October 2016, and then EIA took it out of the whole history. The first tests read the lower, restated values from the start. `wpsr.crude` now holds each week as its report printed it, and the restated value from the report of 13 October 2016. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.60% | +4.43% |
| Sharpe ratio, net | +0.256 | +0.246 |
| Maximum drawdown | -51.9% | -52.0% |
| Deflated Sharpe ratio | 0.904 | 0.894 |

The verdict does not change.
