# NOC and GLD geopolitical defense-and-bullion barbell

## In brief

- **Claim:** Pairing `NOC` with `GLD` under trend-filtered inverse-volatility sizing harvests geopolitical and fiscal stress with low market beta.
- **Rule:** Monthly, hold each ticker in `NOC` and `GLD` with a positive 200-day return, inverse-volatility weighted (63d) to 15% volatility, else T-bills.
- **Result:** Net +10.59%/yr at 13.57% volatility (Sharpe +0.52, max drawdown -42.00%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Apergis et al. (2018), Caldara and Iacoviello (2022), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). `NOC` and `GLD` share a 0.054 daily correlation across 5,561 overlapping days while responding to geopolitical and monetary shocks from complementary channels.

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29, with `GLD` joining in 2004), net return was +10.59%/yr at 13.57% volatility (Sharpe +0.523, Sortino +0.76, max drawdown -42.00%), versus +11.05%/yr (Sharpe +0.386, max drawdown -70.26%) for 1/N buy-and-hold. It passed both DSR (1.000) and StepM, posting an FF5+Mom market beta of +0.243 ± 0.015 (`R^2 = 0.096`) and alpha of +3.71% ± 2.03%. Post-2019 out-of-sample Sharpe was +0.732 versus +0.739 for the benchmark.
