## In brief

- **Claim:** Holding the top two U.S. aerospace and defense primes (`LMT`, `GD`, `RTX`, `BA`) by 126-day return with a 200-day trend gate captures program winners while avoiding laggards (Antonacci, 2014).
- **Rule:** Monthly, hold the top two of `LMT`, `GD`, `RTX`, and `BA` by 126-day return with positive 200-day return, scaled to 20% target vol; unfilled slots hold bills.
- **Result:** Sharpe +0.31 against +0.41 for 1/N from 1962 to 2026, with a drawdown of 81% against 84%; candidate.

## Thesis

Cross-sectional rotation across the four registered U.S. aerospace and defense primes tests whether concentrating in the two strongest trailing performers improves risk-adjusted returns relative to a static equal-weight basket across 64 years.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `lmt-defense-stack-rotation` returned +9.22%/yr at 18.38% volatility (Sharpe +0.313, max drawdown −80.52%, DSR 0.994), earning a `candidate` verdict but failing StepM. Static `1/N` beat it decisively on annual return (+12.72% vs +9.22%) and full-sample Sharpe (+0.407 vs +0.313), though the rule slightly edged `1/N` post-2013 OOS (+0.631 vs +0.612) by sidestepping Boeing's post-2019 slump.

## Caveats

- Concentration into two correlated primes leaves an 80.52% maximum drawdown, barely better than `1/N` (−84.33%).
- Fails StepM, `after the source`, and `excess after costs and tax` (exposure null `p = 0.965`).
