# ABT, VHT, and GLD healthcare-bullion triad

## In brief

- **Claim:** Blending `ABT` with `VHT` and `GLD` dilutes single-company recall tail risk while retaining low-beta healthcare compounding.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 12% volatility, bills otherwise.
- **Result:** 10.12% a year, 11.46% volatility, Sharpe 0.56, Sortino 0.80, max drawdown -21.96%; candidate.

## Thesis

High-R&D device makers face periodic recall and litigation shocks ([medical-device-recalls-financial-impact.md](../../docs/literature/medical-device-recalls-financial-impact.md)). Blending `ABT` with diversified healthcare (`VHT`) and bullion (`GLD`) under trend-filtered inverse-volatility targeting ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should smooth idiosyncratic drawdowns and lift risk-adjusted returns.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the triad returned 10.12% net per year with 11.46% volatility, a 0.56 Sharpe ratio, and a -21.96% maximum drawdown, beating buy-and-hold's 0.50 Sharpe and cutting drawdown in half from -45.73%. Market beta averaged 0.29, FF5+Mom alpha was +2.10% per year (SE 1.43%, R² 0.240), and post-2015 out-of-sample Sharpe reached +0.82 versus +0.88. It passed DSR (1.000) and StepM, earning `candidate`.
