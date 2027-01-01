# ABT, GLD, and VGSH crisis-barbell triad

## In brief

- **Claim:** Pairing `ABT` with `GLD` and `VGSH` under an 8% volatility target delivers ultra-low equity beta and tight drawdown control.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 8% volatility, bills otherwise.
- **Result:** 7.32% a year, 6.96% volatility, Sharpe 0.48, Sortino 0.70, max drawdown -14.79%; candidate.

## Thesis

Hospital bargaining power keeps `ABT` margins resilient ([medical-device-price-bargaining.md](../../docs/literature/medical-device-price-bargaining.md)), while short-duration Treasuries (`VGSH`) avoid the long-bond duration shock seen in 2022. Combining `ABT`, `GLD`, and `VGSH` under trend-filtered volatility targeting ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should preserve Sharpe across rate-hike cycles and equity bear markets.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the crisis barbell returned 7.32% net per year with 6.96% volatility, a 0.48 Sharpe ratio, and a -14.79% maximum drawdown, beating buy-and-hold's 0.47 Sharpe and slashing its -45.73% drawdown by two-thirds. It posted the lowest equity beta (0.12) in the 10-strategy suite (FF5+Mom R² 0.139, alpha +1.49% per year) and outperformed out-of-sample after 2015 (+0.89 Sharpe vs +0.66 benchmark). It passed DSR (0.999) and StepM, earning `candidate`.
