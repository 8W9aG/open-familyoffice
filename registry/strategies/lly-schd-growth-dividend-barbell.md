## In brief

- **Claim:** Monthly momentum switching between `LLY` and `SCHD` pairs high-multiple pharma growth with quality dividend value (Asness, Moskowitz and Pedersen, 2013).
- **Rule:** Monthly, hold the stronger of `LLY` or `SCHD` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +8.11%/yr, Sharpe +0.312, DD −47.27%, DSR 0.989 over 13,547 days; candidate.

## Thesis

Eli Lilly yields about 0.5% and trades on long-horizon pipeline growth, whereas `SCHD` holds mature, cash-generative dividend payers. Monthly momentum switching between the two tests whether style rotation across growth and dividend value improves downside protection over holding both statically.

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `lly-schd-growth-dividend-barbell` returned +8.11%/yr at 13.19% volatility (Sharpe +0.312, Sortino +0.452, max drawdown −47.27%, DSR 0.989), earning a `candidate` verdict. It failed StepM and excess-over-benchmark checks. Across 44 trades (68.1% time in market), it cut maximum drawdown by 22.0 percentage points versus equal-weight `{LLY, SCHD}` (−47.27% vs. −69.30%) while giving up return (+8.11% vs. +11.59%) and Sharpe (+0.312 vs. +0.374). Post-2011 out-of-sample Sharpe was +0.977 vs. +1.126 for equal weight.

## Caveats

- Before `SCHD` listed in October 2011, the rule held `LLY` or three-month Treasury bills alone.
- `SCHD` is a US-domiciled ETF without UK HMRC reporting-fund status, adding offshore income-tax drag for UK accounts.
