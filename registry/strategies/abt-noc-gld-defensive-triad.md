# ABT, NOC, and GLD defensive cross-sector triad

## In brief

- **Claim:** Pairing `ABT`, `NOC`, and `GLD` combines FDA-moat medtech, sovereign defense cash flows, and bullion into a high-Sharpe low-beta sleeve.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 12% volatility, bills otherwise.
- **Result:** 11.78% a year, 12.34% volatility, Sharpe 0.63, Sortino 0.91, max drawdown -24.75%; candidate.

## Thesis

`ABT` derives defensive pricing power from hospital bargaining dynamics ([medical-device-price-bargaining.md](../../docs/literature/medical-device-price-bargaining.md)), while `NOC` draws multi-year sovereign defense budgets and `GLD` hedges monetary shocks. Combining all three under trend-filtered inverse-volatility targeting ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)) should raise Sharpe while keeping equity beta near 0.30.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the triad returned 11.78% net per year with 12.34% volatility, a 0.63 Sharpe ratio, and a -24.75% maximum drawdown, beating buy-and-hold's 0.54 Sharpe and 1/N's 0.52 Sharpe while cutting drawdown from -44.66%. Market beta was 0.30, FF5+Mom alpha reached +3.26% per year (SE 1.60%, R² 0.222), and post-2015 out-of-sample Sharpe was +0.83 versus +0.93. It passed DSR (1.000) and StepM, earning `candidate`.
