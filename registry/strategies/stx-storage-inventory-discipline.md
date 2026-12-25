# STX working-capital and inventory discipline

## In brief

- **Claim:** Holding `STX` when working-capital intensity falls relative to total assets avoids hardware inventory-glut drawdowns.
- **Rule:** Hold `STX` quarterly when `revenue > cogs` and `current_assets / assets` is below its prior filing, else bills.
- **Result:** Sharpe +0.455 against `STX`'s +0.860 from 2011 to 2026, with +11.76%/yr net return and DSR 0.962; candidate.

## Thesis

- **Claim:** Holding `STX` quarterly only when gross profit is positive (`revenue > cogs`) and `current_assets / assets` from `sec-xbrl` declines relative to its prior filing captures lean working-capital execution while avoiding inventory-build gluts.
- **Mechanism:** Belo and Lin (2012) and Thomas and Zhang (2002) document that firms with high inventory growth underperform firms with disciplined inventory growth. Because `sec-xbrl` does not yet expose a separate `inventories` line for CIK `1137789`, `current_assets / assets` serves as an observable quarterly working-capital proxy.
- **Sources:** Belo and Lin (2012), *The Inventory Growth Spread* (`docs/literature/inventory-growth-spread.md`, sample end 2009, published 2012), Thomas and Zhang (2002) (`docs/literature/inventory-changes-future-returns.md`), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `STX`. Hold `STX` long when `filed(revenue) > filed(cogs)` and `ratio(filed(current_assets), filed(assets)) < lag(ratio(filed(current_assets), filed(assets)), 1)`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and trim volatility relative to buy-and-hold `STX`. Refuted if cash accumulation inside `current_assets` corrupts the inventory proxy and causes the rule to fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.963, StepM not passed):** Over 2011-10-04 to 2026-12-21 (3,826 bars, 2,009 in market, 52.5% time in market), the rule returned **+11.85%/yr** net of costs and before UK tax at 29.7% volatility (**Sharpe +0.457**, Sortino +0.66, max drawdown **−71.1%**) against buy-and-hold `STX`'s +36.24%/yr at 44.5% volatility (Sharpe +0.860, max drawdown −70.4%).
- **Thesis evaluation:** Partially held. The rule passed DSR (0.963) and cut realized volatility by a third (29.7% vs. 44.5%), but it did not cut maximum drawdown (−71.1% vs. −70.4%). Because `current_assets` includes cash alongside inventories, booming cash generation during upcycles can raise `current_assets / assets` and prematurely exit the stock; direct XBRL `inventories` data is needed for a cleaner test.
