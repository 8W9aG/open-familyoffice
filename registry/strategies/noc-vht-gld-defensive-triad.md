# NOC, VHT, and GLD non-cyclical defensive triad

## In brief

- **Claim:** Combining `NOC`, `VHT`, and `GLD` under trend-filtered inverse-volatility sizing captures non-cyclical cash flows while limiting drawdowns.
- **Rule:** Monthly, hold each ticker in `NOC`, `VHT`, and `GLD` with a positive 200-day return, inverse-volatility weighted (63d) to 14% volatility, else T-bills.
- **Result:** Net +9.42%/yr at 12.53% volatility (Sharpe +0.48, max drawdown -38.70%) from 1982-11-02 to 2026-12-29, passing DSR and StepM; candidate.

## Thesis

Grounded in Belo, Gala, and Li (2013), Moskowitz, Ooi, and Pedersen (2012), and [NOC.md](../../docs/tickers/NOC.md) (`data_through: 2026-12-29`). Pairing sovereign defense spending (`NOC`), non-cyclical healthcare (`VHT`), and bullion (`GLD`) diversifies away commercial business-cycle exposure.

## Result

Across 11,127 trading days (1982-11-02 to 2026-12-29), net return reached +9.42%/yr at 12.53% volatility (Sharpe +0.478, Sortino +0.69, max drawdown -38.70%), versus +10.59%/yr (Sharpe +0.373, max drawdown -70.26%) for 1/N buy-and-hold. It passed both DSR (0.999) and StepM, with an FF5+Mom market beta of +0.303 ± 0.017 (`R^2 = 0.168`) and alpha of +1.98% ± 1.79%. Post-2009 out-of-sample Sharpe reached +0.934 versus +1.037 for the benchmark.
