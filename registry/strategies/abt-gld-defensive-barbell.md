# ABT and GLD defensive-bullion barbell

## In brief

- **Claim:** Pairing `ABT` with `GLD` under trend-filtered inverse-volatility weighting exploits their 0.012 daily correlation to lift risk-adjusted returns.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 12% volatility, bills otherwise.
- **Result:** 10.04% a year, 11.62% volatility, Sharpe 0.55, Sortino 0.78, max drawdown -26.12%; candidate.

## Thesis

Over 5,562 overlapping sessions, `ABT` and `GLD` exhibit near-zero daily correlation (0.012, `docs/tickers/ABT.md`). Pairing FDA-moat medtech compounding ([medical-device-regulation-innovation.md](../../docs/literature/medical-device-regulation-innovation.md)) with physical gold under volatility targeting ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should improve Sharpe over equal-weight buy-and-hold while keeping equity beta low.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the barbell returned 10.04% net per year with 11.62% volatility, a 0.55 Sharpe ratio, and a -26.12% maximum drawdown, beating buy-and-hold's 0.50 Sharpe and reducing its -45.73% drawdown by 43%. Market beta averaged 0.23, FF5+Mom alpha reached +2.82% per year (SE 1.52%, R² 0.162), and post-2015 out-of-sample Sharpe was +0.79 versus +0.84. It passed DSR (1.000) and StepM, earning `candidate`.
