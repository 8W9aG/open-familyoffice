# NOC, GLD, and VGIT three-pillar all-weather sleeve

## In brief

- **Claim:** Combining `NOC`, `GLD`, and `VGIT` under trend-filtered inverse-volatility sizing builds an uncorrelated all-weather sleeve with low drawdown.
- **Rule:** Monthly, hold each ticker in `NOC`, `GLD`, and `VGIT` with a positive 200-day return, inverse-volatility weighted (63d) to 12% volatility, else T-bills.
- **Result:** Net +8.05%/yr at 10.20% volatility (Sharpe +0.44, max drawdown -32.42%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Capelle-Blancard and Couderc (2008), Berndt, Lustig, and Yeltekin (2012), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). `NOC` shows near-zero correlation with both `GLD` (0.054) and aggregate U.S. bonds (-0.020), letting three orthogonal macro engines share risk equally.

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29), net return was +8.05%/yr at 10.20% volatility (Sharpe +0.436, Sortino +0.63, max drawdown -32.42%), versus +9.72%/yr (Sharpe +0.341, max drawdown -70.26%) for 1/N buy-and-hold. It passed both DSR (0.998) and StepM, with an FF5+Mom market beta of +0.154 ± 0.012 (`R^2 = 0.073`, alpha +2.20% ± 1.57%). Post-2008 out-of-sample Sharpe rose to +0.832, beating the benchmark's +0.814 over 4,525 bars.
