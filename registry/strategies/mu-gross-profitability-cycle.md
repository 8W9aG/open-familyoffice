# Micron gross-profitability cycle timing

## In brief

- **Claim:** Holding `MU` quarterly only when gross profitability is positive and rising sidesteps memory-cycle margin troughs.
- **Rule:** Hold `MU` long when `(revenue - cogs) / assets` exceeds zero and its prior filing, else bills.
- **Result:** Sharpe +0.49 against `MU`'s +0.87 from 2012 to 2026, with a drawdown of 74.1% against 73.8%; candidate.

## Thesis

- **Claim:** Holding `MU` only when point-in-time gross profitability `(revenue - cogs) / assets` is positive and expanding year-over-year improves risk-adjusted returns over buy-and-hold `MU` by sidestepping memory-cycle margin troughs.
- **Mechanism:** Semiconductor memory manufacturing combines high fixed wafer-fab depreciation with cyclical DRAM and NAND pricing. When bit supply outstrips demand, gross margins collapse (reaching −9.1% in fiscal 2023), whereas tight supply drives extreme operating leverage (80.7% in fiscal 2026). Rotating into three-month Treasury bills when gross profitability contracts avoids protracted earnings troughs.
- **Sources:** Novy-Marx (2013), *The Other Side of Value: The Gross Profitability Premium* (`docs/literature/gross-profitability-premium.md`, sample end 2009, published 2013), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `MU`. Compute `gp_a = (filed(revenue) - filed(cogs)) / filed(assets)` from `sec-xbrl`. Hold `MU` 100% long when `gp_a > 0` and `gp_a > lag(gp_a, 1)`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to cut maximum drawdown and raise net Sharpe above buy-and-hold `MU`. Refuted if annual XBRL filing lag causes late exits and late re-entries so net Sharpe trails `MU` or fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.970):** Over 2012-01-04 to 2026-12-22 (3,764 bars, 2,002 in market), the rule returned **+13.8%/yr** net of costs and before UK tax at 39.6% volatility (**Sharpe +0.49**, Sortino +0.73, max drawdown **−74.1%**) against buy-and-hold `MU`'s +37.4%/yr at 50.5% volatility (Sharpe +0.87, max drawdown −73.8%).
- **Thesis evaluation:** The rule cleared DSR (0.970 vs. 0.95) and cut volatility by 10.9 percentage points, but annual 10-K filing lags caused late exits and missed early recoveries, leaving net Sharpe and total return below `MU`.
- **Proxy limits:** `sec-xbrl` currently stores annual `revenue` and `cogs` for CIK 723125; quarterly XBRL flow extraction is recorded under `wanted`.
