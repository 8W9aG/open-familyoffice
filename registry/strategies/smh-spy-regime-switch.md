## In brief

- **Claim:** Monthly momentum switching between `SMH` and `SPY` captures chip booms while stepping into broad equities during busts (Moskowitz and Grinblatt, 1999).
- **Rule:** Monthly, hold the stronger of `SMH` or `SPY` by 126-day return at 20% target vol when its 200-day return is positive; else bills.
- **Result:** +10.50%/yr, Sharpe +0.574, DD −29.73%, DSR 1.000, StepM pass over 8,321 days; candidate.

## Thesis

Specialized sector ETFs attract extrapolative inflows during booms and suffer deep multi-year drawdowns during busts (Ben-David et al., 2023). Rotating monthly between concentrated silicon (`SMH`) and the broad S&P 500 (`SPY`) under a 200-day trend gate and 20% volatility target tests whether cross-regime switching beats a static 50/50 split.

## Result

From `1993-12-02` to `2026-12-23` (8,321 trading days), `smh-spy-regime-switch` returned +10.50%/yr at 16.71% volatility (Sharpe +0.574, Sortino +0.810, max drawdown −29.73%, DSR 1.000), earning a `candidate` verdict and passing StepM on alpha. It beat equal-weight `{SMH, SPY}` on Sharpe (+0.574 vs. +0.496), beat it out of sample after 1995 (+0.732 vs. +0.584), and cut max drawdown by 39.9 percentage points (−29.73% vs. −69.61%) across 19 trades while invested 79.4% of days.

## Caveats

- Before `SMH` listed in June 2000, the rule held `SPY` or Treasury bills alone.
- Monthly switching lags sudden intra-month chip selloffs such as Q4 2026.
