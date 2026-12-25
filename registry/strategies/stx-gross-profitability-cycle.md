# STX gross-profitability cycle timing

## In brief

- **Claim:** Holding `STX` only when SEC XBRL gross profitability is positive and rising captures HDD margin upcycles and avoids downturns.
- **Rule:** Hold `STX` quarterly when point-in-time `(revenue - cogs) / assets` is positive and exceeds its prior filing, else bills.
- **Result:** Sharpe +0.585 against `STX`'s +0.860 from 2011 to 2026, with +19.19%/yr net return and a 62.2% drawdown (DSR 0.989); candidate.

## Thesis

- **Claim:** Holding `STX` quarterly only when point-in-time gross profitability `(revenue - cogs) / assets` from `sec-xbrl` is positive and higher than its prior filing captures the highest-return phase of the HDD manufacturing cycle while sitting in Treasury bills during margin contractions.
- **Mechanism:** Novy-Marx (2011, 2013) shows that operating leverage and gross profitability predict future returns. Seagate's vertically integrated head and media factories convert rising nearline demand and HAMR Mozaic mix into sharp gross-profitability expansion (FY2023 18.3% gross margin to FY2026 45.6%).
- **Sources:** Novy-Marx (2011), *Operating Leverage* (`docs/literature/operating-leverage-returns.md`, sample end 2009, published 2011), Novy-Marx (2013) (`docs/literature/gross-profitability-premium.md`), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `STX`. Compute `ratio(difference(filed(revenue), filed(cogs)), filed(assets))` from `sec-xbrl`. Hold `STX` long when positive and greater than its prior filing; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to capture major earnings upcycles with lower volatility and drawdown than buy-and-hold `STX`. Refuted if annual filing lag causes the rule to miss cycle inflections and fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.989, StepM not passed):** Over 2011-10-04 to 2026-12-21 (3,826 bars, 2,130 in market, 55.7% time in market), the rule returned **+19.22%/yr** net of costs and before UK tax at 36.2% volatility (**Sharpe +0.586**, Sortino +0.86, max drawdown **−62.2%**) against buy-and-hold `STX`'s +36.24%/yr at 44.5% volatility (Sharpe +0.860, max drawdown −70.4%).
- **Thesis evaluation:** Partially held. `stx-gross-profitability-cycle` delivered the highest annual return (+19.22%) and highest net Sharpe (+0.586) of all ten `STX` strategies while cutting volatility (36.2% vs. 44.5%) and drawdown (−62.2% vs. −70.4%). Because `sec-xbrl` updates `revenue` and `cogs` annually for CIK `1137789`, the rule enters early-cycle rebounds late and trails buy-and-hold `STX`'s +0.860 post-2011 Sharpe.
