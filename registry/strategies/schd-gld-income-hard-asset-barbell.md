## In brief

- **Claim:** Monthly momentum switching between `SCHD` and `GLD` pairs quality dividends with an uncorrelated hard-asset hedge (Asness, Moskowitz and Pedersen, 2013).
- **Rule:** Monthly, hold the stronger of `SCHD` or `GLD` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +11.27%/yr, Sharpe +0.736, DD −25.84%, DSR 1.000, StepM pass over 5,340 days; candidate.

## Thesis

`SCHD` carries near-zero daily correlation (+0.064) to `GLD` over its full history. Switching monthly between quality dividend equities and gold under a 200-day trend gate tests whether low-turnover momentum captures equity compounding and gold hedges without sitting in losing regimes.

## Result

From `2005-10-04` to `2026-12-24` (5,340 trading days), `schd-gld-income-hard-asset-barbell` returned +11.27%/yr at 13.62% volatility (Sharpe +0.736, Sortino +1.039, max drawdown −25.84%, DSR 1.000), earning a `candidate` verdict and passing StepM on alpha. It cut max drawdown versus equal-weight `{SCHD, GLD}` (−25.84% vs. −29.41%) across 11 trades while invested 89.8% of days. Post-2011 out-of-sample Sharpe was +0.749 vs. +0.889 for equal weight.

## Caveats

- Before `SCHD` listed in October 2011, the rule held `GLD` or Treasury bills alone.
- `SCHD` lacks UK HMRC reporting-fund status, so realised gains on `SCHD` face UK offshore income tax while `GLD` is a reporting fund.
