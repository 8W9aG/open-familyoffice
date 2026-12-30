# NOC, GLD, and BTC-USD uncorrelated defense-and-hard-asset triad

## In brief

- **Claim:** Pairing `NOC` with `GLD` and `BTC-USD` under trend-filtered inverse-volatility sizing improves risk-adjusted returns with low equity beta.
- **Rule:** Monthly, hold each ticker in `NOC`, `GLD`, and `BTC-USD` with a positive 200-day return, inverse-volatility weighted (63d) to 16% volatility, else T-bills.
- **Result:** Net +12.49%/yr at 14.58% volatility (Sharpe +0.61, max drawdown -45.16%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Rogerson (1989), Moskowitz, Ooi, and Pedersen (2012), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). `NOC` exhibits near-zero daily correlation with `GLD` (0.054) and `BTC-USD` (0.043), combining sovereign defense cash flows with bullion and digital scarcity.

## Result

Across 12,429 bars (1982-11-02 to 2026-12-29, with `GLD` joining in 2004 and `BTC-USD` in 2015), net return reached +12.49%/yr at 14.58% volatility (Sharpe +0.610, Sortino +0.90, max drawdown -45.16%), versus +14.83%/yr (Sharpe +0.505, max drawdown -70.26%) for 1/N buy-and-hold. It passed both DSR (1.000) and StepM, with a 44-year FF5+Mom market beta of +0.260 ± 0.016 (`R^2 = 0.098`) and annualized alpha of +5.78% ± 2.18%. Post-2009 out-of-sample Sharpe rose to +1.097 versus +0.784 for the benchmark over 5,575 bars.
