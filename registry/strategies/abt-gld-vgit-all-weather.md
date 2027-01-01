# ABT, GLD, and VGIT all-weather risk-parity triad

## In brief

- **Claim:** Pairing `ABT`, `GLD`, and `VGIT` under trend-filtered inverse-volatility weighting builds a near-orthogonal all-weather sleeve.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 10% volatility, bills otherwise.
- **Result:** 8.11% a year, 8.87% volatility, Sharpe 0.48, Sortino 0.69, max drawdown -18.44%; candidate.

## Thesis

`ABT` exhibits 0.007 daily correlation with `AGG` and 0.012 with `GLD` (`docs/tickers/ABT.md`). Pairing defensive medical-device earnings ([medical-device-regulation-innovation.md](../../docs/literature/medical-device-regulation-innovation.md)) with intermediate Treasuries and bullion under volatility management ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should balance inflation and recession regimes at minimal equity beta.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the triad returned 8.11% net per year with 8.87% volatility, a 0.48 Sharpe ratio, and a -18.44% maximum drawdown, matching buy-and-hold's 0.48 Sharpe while cutting drawdown by more than half from -45.73%. Equity market beta fell to 0.15, FF5+Mom R² dropped to 0.135 (alpha +1.93% per year, SE 1.19%), and post-2015 out-of-sample Sharpe edged ahead of the benchmark (+0.67 vs +0.65). It passed DSR (0.999) and StepM, earning `candidate`, while missing the strict excess-Sharpe gate.
