## In brief

- **Claim:** Monthly momentum switching between `IBB` and `GLD` pairs biotechnology upside with an uncorrelated hard-asset hedge (Asness, Moskowitz and Pedersen, 2013).
- **Rule:** Monthly, hold the stronger of `IBB` or `GLD` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +7.03%/yr, Sharpe +0.433, DD −40.49%, DSR 0.985 over 6,285 days; candidate.

## Thesis

`IBB` has near-zero daily correlation (+0.054) to `GLD` across their full overlap. Monthly momentum switching under a 200-day trend gate tests whether low-turnover rotation captures biotech expansions and gold hedges while avoiding multi-year biotech drawdowns.

## Result

From `2002-01-03` to `2026-12-24` (6,285 trading days), `ibb-gld-biotech-gold-barbell` returned +7.03%/yr at 14.72% volatility (Sharpe +0.433, Sortino +0.603, max drawdown −40.49%, DSR 0.985), earning a `candidate` verdict. It failed StepM on alpha against zero. Across 15 trades (85.1% time in market), it cut maximum drawdown by 14.1 percentage points versus equal-weight `{IBB, GLD}` (−40.49% vs. −54.63%) while matching its Sharpe (+0.433 vs. +0.440). Post-2011 out-of-sample Sharpe was +0.654 vs. +0.735 for equal weight.

## Caveats

- Before `GLD` listed in November 2004, the rule held `IBB` or Treasury bills alone.
- `IBB` lacks UK HMRC reporting-fund status, so realised gains on `IBB` face UK offshore income tax while `GLD` is a reporting fund.
