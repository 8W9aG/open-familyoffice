# NOC and VGIT defense-duration risk parity

## In brief

- **Claim:** Pairing `NOC` with intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing reduces drawdown and equity correlation.
- **Rule:** Monthly, hold each ticker in `NOC` and `VGIT` with a positive 200-day return, inverse-volatility weighted (63d) to 10% volatility, else T-bills.
- **Result:** Net +6.65%/yr at 8.39% volatility (Sharpe +0.37, max drawdown -25.76%) from 1982-11-02 to 2026-12-29, passing DSR; candidate.

## Thesis

Grounded in Berndt, Lustig, and Yeltekin (2012), Moreira and Muir (2017), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). `NOC` exhibits a -0.020 daily correlation with aggregate U.S. bonds, making intermediate sovereign duration a direct stabilizer for single-name defense equity.

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29, with `VGIT` joining in 2009), net return was +6.65%/yr at 8.39% volatility (Sharpe +0.365, Sortino +0.53, max drawdown -25.76%), versus +8.90%/yr (Sharpe +0.311, max drawdown -70.26%) for 1/N buy-and-hold. It passed DSR (0.992) but did not pass StepM, posting an FF5+Mom market beta of +0.144 ± 0.011 (`R^2 = 0.084`, alpha +0.94% ± 1.29%). Post-2015 out-of-sample Sharpe was +0.518 versus +0.593 for the benchmark.
