## In brief

- **Claim:** Monthly momentum switching between `LLY` and `GLD` pairs pharmaceutical growth with a near-zero-correlation hard-asset hedge (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LLY` or `GLD` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +9.27%/yr, Sharpe +0.380, DD −37.20%, DSR 0.997 over 13,547 days; candidate.

## Thesis

`LLY` has a 0.034 daily correlation and 0.05 beta to `GLD` across 5,559 overlapping trading days. Switching monthly between an innovation-driven drug compounder and physical gold under a 200-day trend gate tests whether an orthogonal macro hedge cuts secular patent-cliff and equity bear-market drawdowns.

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `lly-gld-innovation-gold-barbell` returned +9.27%/yr at 13.99% volatility (Sharpe +0.380, Sortino +0.551, max drawdown −37.20%, DSR 0.997), earning a `candidate` verdict and the highest full-sample Sharpe of all ten `LLY` rules. It failed StepM and excess-over-benchmark checks. Across 36 trades (74.2% time in market), it cut maximum drawdown by 24.2 percentage points versus equal-weight `{LLY, GLD}` (−37.20% vs. −61.35%) while nearly matching its Sharpe (+0.380 vs. +0.394). Post-2013 out-of-sample Sharpe was +0.923 vs. +1.069 for equal weight.

## Caveats

- Before `GLD` listed in November 2004, the rule held `LLY` or three-month Treasury bills alone.
- Realised gains on `LLY` and `GLD` incur capital gains tax on switches, reducing after-tax compounding relative to buy-and-hold.
