# XAR, GLD, and BTC-USD uncorrelated defense-and-hard-asset triad

## In brief

- **Claim:** Combining modified equal-weight defense (`XAR`), gold (`GLD`), and bitcoin (`BTC-USD`) under trend-filtered inverse-volatility weighting delivers high Sharpe with low equity beta.
- **Rule:** Hold each asset with positive 200-day return, weighted inversely by 63-day volatility to a 16% annual target; park excluded sleeves in bills.
- **Result:** Net +15.17%/yr, Sharpe +0.89, max drawdown -24.28%, DSR 1.000, StepM pass; candidate.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) records low daily correlations between `XAR` and `GLD` (0.114) and `BTC-USD` (0.214). Grounded in [Willenbrock (2011)](../../docs/literature/diversification-return-portfolio-rebalancing.md) and Moskowitz, Ooi, and Pedersen (2012), monthly inverse-volatility rebalancing across sovereign defense, physical bullion, and digital scarcity harvests diversification return while truncating single-asset bear markets.

## Result

Net annual return reached +15.17% at 15.27% volatility (+0.892 Sharpe, +1.29 Sortino), cutting the 1/N buy-and-hold max drawdown from -80.80% to -24.28% with a +0.218 market beta (`FF5 + momentum` alpha +11.75% ± 3.13%, `R^2` 0.137). Both DSR (1.000) and StepM pass. After the 2015-12-31 source cutoff, when all three sleeves trade live, Sharpe rises to +0.97 against the benchmark's +0.87.
