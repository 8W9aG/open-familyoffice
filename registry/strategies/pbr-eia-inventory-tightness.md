# PBR conditioned on EIA crude inventory tightness

## In brief

- **Claim:** Falling U.S. crude inventories signal tight supply and higher convenience yield for `PBR` (Gorton, Hayashi, and Rouwenhorst, 2013).
- **Rule:** Weekly hold `PBR` (25% vol target) when EIA `wpsr.crude` stocks fell over 13 releases and `PBR` 126d return > 0; else T-bills.
- **Result:** 2011–2026 (3,801d): +2.93%/yr, Sharpe +0.151, DSR 0.722, max DD -42.0% vs. B&H +4.01%/yr, Sharpe +0.298; rejected.

## Thesis

Under the Theory of Storage (`docs/literature/commodity-futures-fundamentals.md`), falling physical crude inventories raise convenience yield and commodity risk premia, supporting upstream producer cash flows.

## Test

Each week the rule checks whether point-in-time EIA commercial crude stocks declined over 13 weekly releases and `PBR`'s trailing 126-day return is positive, scaling `PBR` to 25% volatility and holding Treasury bills otherwise.

## Findings

Physical inventory gating outperformed CFTC positioning (`pbr-cot-crude-positioning`, Sharpe +0.030) and cut post-2011 max drawdown from -90.5% to -42.0% at 14.29% volatility. However, sitting in cash 74.8% of the time (16.0% mean gross exposure) left net Sharpe (+0.151, DSR 0.722) below buy-and-hold (+0.298, `exposure null p = 0.520`).
