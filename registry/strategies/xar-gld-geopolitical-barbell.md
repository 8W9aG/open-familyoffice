# XAR and GLD geopolitical diversification barbell

## In brief

- **Claim:** Pairing equal-weighted aerospace and defense (`XAR`) with gold (`GLD`) under trend-filtered inverse-volatility sizing harvests geopolitical diversification return at low equity beta.
- **Rule:** Monthly, hold `XAR` and `GLD` when trailing 200-day return exceeds zero, inverse-volatility weighted (63 days) to a 14% target; hold bills otherwise.
- **Result:** Net +11.86%/yr, Sharpe +0.78, max drawdown -23.56%, DSR 1.000, StepM pass; candidate.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) shows a 0.114 daily correlation between `XAR` and `GLD`. Grounded in [Booth and Fama (1992)](../../docs/literature/diversification-returns-asset-contributions.md) and [Caldara and Iacoviello (2022)](../../docs/literature/measuring-geopolitical-risk.md), pairing defense procurement equities with physical bullion captures geopolitical tailwinds while avoiding broad equity-beta overload.

## Result

Net annual return reached +11.86% at 13.29% volatility (+0.778 Sharpe vs +0.750 buy-and-hold), cutting max drawdown from -39.52% to -23.56% at a +0.191 market beta (`FF5 + momentum` alpha +8.07% ± 2.68%, `R^2` 0.145). Both DSR (1.000) and StepM pass. After 2015-12-31, Sharpe improves to +0.83 versus +0.77 for the benchmark.
