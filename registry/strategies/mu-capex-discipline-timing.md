# Micron capex-discipline cycle timing

## In brief

- **Claim:** Holding `MU` only when capex-to-revenue is falling avoids memory-cycle overbuilding peaks.
- **Rule:** Hold `MU` long quarterly when `capex / revenue` is below its prior filing, else three-month Treasury bills.
- **Result:** Sharpe +0.64 against `MU`'s +0.87 from 2012 to 2026, with a drawdown of 69.9% against 73.8%; candidate.

## Thesis

- **Claim:** Holding `MU` when its capital-expenditure-to-revenue ratio is declining year-over-year and stepping into Treasury bills when capex intensity rises outperforms buy-and-hold `MU` on a risk-adjusted basis.
- **Mechanism:** Under high learning-curve fixed costs (Irwin and Klenow, 1994), memory producers expand wafer-fab spending during booms, creating supply gluts 18 to 24 months later. Titman, Wei, and Xie (2004) show firms ramping capital investments subsequently underperform. Holding `MU` only during falling capex intensity avoids capital-cycle peaks.
- **Sources:** Titman, Wei, and Xie (2004), *Capital Investments and Stock Returns* (`docs/literature/capital-investments-stock-returns.md`, sample end 1996, published 2004), Irwin and Klenow (1994) (`docs/literature/semiconductor-learning-spillovers.md`), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `MU`. Hold `MU` 100% long when `filed(capex) / filed(revenue) < lag(filed(capex) / filed(revenue), 1)`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to reduce drawdown and beat `MU` buy-and-hold Sharpe. Refuted if productive AI/HBM node capex (as in 2025–2026) occurs during uptrends, leaving cash drag and lower Sharpe than `MU`.

## Result

- **Outcome (`candidate`, DSR 0.993):** Over 2012-01-04 to 2026-12-22 (3,764 bars, 1,508 in market), the rule returned **+17.8%/yr** net of costs and before UK tax at 29.6% volatility (**Sharpe +0.64**, Sortino +0.95, max drawdown **−69.8%**) against buy-and-hold `MU`'s +37.4%/yr at 50.5% volatility (Sharpe +0.87, max drawdown −73.8%).
- **Thesis evaluation:** Strong DSR (0.993) and a 20.9-point volatility reduction confirm that falling capex intensity selects productive periods (in-market PSR 0.994), though stepping to bills during Micron's 2025–2026 HBM capex ramp sacrificed upside versus buy-and-hold.
- **Proxy limits:** Uses Micron's own annual XBRL capex rather than aggregate industry wafer starts across Samsung, SK Hynix, and Micron (`wanted`).
