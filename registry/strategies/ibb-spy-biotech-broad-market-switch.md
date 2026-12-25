## In brief

- **Claim:** Monthly momentum switching between `IBB` and `SPY` rotates between biotechnology and broad US equities (Moskowitz, Ooi and Pedersen, 2012).
- **Rule:** Monthly, hold the stronger of `IBB` or `SPY` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +7.30%/yr, Sharpe +0.418, DD −33.76%, DSR 0.992 over 8,322 days; candidate.

## Thesis

`IBB` carries a 0.694 daily correlation and 0.94 beta to `SPY`, yet suffered a 62.85% maximum drawdown in 2001–2002. Rotating monthly between `IBB` and `SPY` under a 200-day trend gate tests whether stepping into broad equities preserves compounding while capping sector crash risk.

## Result

From `1993-12-02` to `2026-12-24` (8,322 trading days), `ibb-spy-biotech-broad-market-switch` returned +7.30%/yr at 13.74% volatility (Sharpe +0.418, Sortino +0.580, max drawdown −33.76%, DSR 0.992), earning a `candidate` verdict. It failed StepM on alpha against zero. Across 21 trades (83.2% time in market), it cut maximum drawdown by 21.8 percentage points versus equal-weight `{IBB, SPY}` (−33.76% vs. −55.60%), while trailing on Sharpe (+0.418 vs. +0.480). Post-2009 out-of-sample Sharpe was +0.568 vs. +0.840 for equal weight.

## Caveats

- History from 1993 to 2001 predates `IBB` and reflects `SPY` trend-following alone.
- Neither `IBB` nor `SPY` has UK HMRC reporting-fund status, creating a UK offshore income tax drag on switches.
