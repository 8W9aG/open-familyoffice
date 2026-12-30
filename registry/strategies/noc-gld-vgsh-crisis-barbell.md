# NOC, GLD, and VGSH ultra-defensive crisis barbell

## In brief

- **Claim:** Pairing `NOC` and `GLD` with short-term Treasuries (`VGSH`) under trend-filtered inverse-volatility sizing cuts drawdown and equity beta near zero.
- **Rule:** Monthly, hold each ticker in `NOC`, `GLD`, and `VGSH` with a positive 200-day return, inverse-volatility weighted (63d) to 10% volatility, else T-bills.
- **Result:** Net +7.45%/yr at 8.44% volatility (Sharpe +0.45, max drawdown -25.76%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Rogerson (1994), Caldara and Iacoviello (2022), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). Combining a 0.56-beta defense prime with physical bullion and short-duration sovereign bills targets crisis resilience and minimal market correlation.

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29), net return was +7.45%/yr at 8.44% volatility (Sharpe +0.449, Sortino +0.66, max drawdown -25.76%), cutting 1/N buy-and-hold's -70.26% drawdown by nearly two-thirds (benchmark Sharpe +0.338). It passed both DSR (0.999) and StepM, delivering the lowest long-only FF5+Mom market beta in the suite at +0.128 ± 0.010 (`R^2 = 0.070`, alpha +1.95% ± 1.31%). Post-2019 out-of-sample Sharpe reached +0.684, beating the benchmark's +0.529.
