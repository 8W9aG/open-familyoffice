# GOOG volatility-managed trend following

## In brief

- **Claim:** Applying a 200-day trend filter and 18% volatility target to `GOOG` alone cuts its 65% maximum drawdown while preserving positive risk-adjusted returns.
- **Rule:** Monthly hold `GOOG` when its trailing 200-day return is positive, scaled to 18% target volatility (63d), else three-month bills.
- **Result:** 2005–2026, +9.2% a year net, Sharpe +0.50, max drawdown -45.3%; candidate.

## Thesis

`GOOG` shows persistent volatility clustering (lag-1 absolute return autocorrelation 0.157) and sharp negative returns in high-VIX stress regimes (-0.475%/day in Condition 3; [GOOG](../../docs/tickers/GOOG.md)). Volatility-managed trend following (Moreira and Muir, 2017; Moskowitz, Ooi, and Pedersen, 2012) tests whether single-stock risk timing improves on buy-and-hold.

## Result

Across 5,406 bars (2005-07-05 to 2026-12-29), the rule earns +9.23% a year net at 17.19% volatility (Sharpe +0.50 versus +0.67 buy-and-hold, max drawdown -45.33% versus -65.29%). It passes DSR (0.990) and cuts market beta to 0.444 (`R^2 = 0.287`), but sacrifices right-tail rebounds on positive-skew `GOOG`, missing StepM and trailing multi-asset gold/Treasury pairings.
