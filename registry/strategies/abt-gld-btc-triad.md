# ABT, GLD, and BTC-USD trend-filtered triad

## In brief

- **Claim:** Pairing `ABT` with `GLD` and `BTC-USD` under trend-filtered inverse-volatility sizing harvests uncorrelated compounding at low equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 12% volatility, bills otherwise.
- **Result:** 11.56% a year, 11.84% volatility, Sharpe 0.65, Sortino 0.94, max drawdown -21.97%; candidate.

## Thesis

`ABT` carries near-zero daily correlation with `GLD` (0.012) and `BTC-USD` (0.105) (`docs/tickers/ABT.md`). Combining FDA-barrier medical device cash flows ([medical-device-regulation-innovation.md](../../docs/literature/medical-device-regulation-innovation.md)) with monetary hedges under volatility management ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should raise risk-adjusted returns while capping equity beta and single-asset drawdowns.

## Result

From `1981-01-05` to `2026-12-30` (`12,893` sessions), the strategy returned 11.56% net per year with 11.84% volatility, a 0.65 Sharpe ratio, and a -21.97% maximum drawdown, compared with 0.61 Sharpe and -80.71% drawdown for buy-and-hold. Market beta stayed at 0.24, Fama-French five-factor plus momentum alpha reached +4.46% per year (SE 1.57%, R² 0.159), and post-2015 out-of-sample Sharpe reached +1.04 versus +0.83 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, though it missed the monthly excess-Sharpe check against buy-and-hold.
