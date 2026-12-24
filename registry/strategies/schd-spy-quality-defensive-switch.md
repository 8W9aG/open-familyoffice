## In brief

- **Claim:** Monthly momentum switching between `SCHD` and `SPY` balances defensive quality dividends with broad equity rallies (Asness, Frazzini and Pedersen, 2019).
- **Rule:** Monthly, hold the stronger of `SCHD` or `SPY` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +7.28%/yr, Sharpe +0.459, DD −33.64%, DSR 0.996 over 8,322 days; candidate.

## Thesis

`SCHD` screens for profitability, cash-flow coverage, and 10-year dividend consistency, giving it a 0.80 beta to `SPY`. Switching monthly between `SCHD` and `SPY` under a 200-day trend gate tests whether pairing quality-dividend defense with broad equity beta improves risk-adjusted returns.

## Result

From `1993-12-02` to `2026-12-24` (8,322 trading days), `schd-spy-quality-defensive-switch` returned +7.28%/yr at 12.56% volatility (Sharpe +0.459, Sortino +0.631, max drawdown −33.64%, DSR 0.996), earning a `candidate` verdict while missing StepM. It cut max drawdown by 21.8 percentage points versus equal-weight `{SCHD, SPY}` (−33.64% vs. −55.40%) across 24 trades while invested 78.7% of days. Post-2016 out-of-sample Sharpe was +0.542 vs. +0.952 for equal weight.

## Caveats

- Before `SCHD` listed in October 2011, the rule held `SPY` or Treasury bills alone.
- Neither `SCHD` nor `SPY` holds UK HMRC reporting-fund status, so frequent switches create UK offshore income tax drag.
