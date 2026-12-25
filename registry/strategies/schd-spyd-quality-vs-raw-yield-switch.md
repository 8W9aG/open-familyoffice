## In brief

- **Claim:** Monthly momentum switching between `SCHD` and `SPYD` captures shifts between quality-screened and raw high-yield dividends (Novy-Marx, 2013).
- **Rule:** Monthly, hold the stronger of `SCHD` or `SPYD` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +4.89%/yr, Sharpe +0.319, DD −25.40%, DSR 0.886 over 3,597 days; rejected.

## Thesis

`SCHD` filters for profitability, cash-flow coverage, and 10-year dividend persistence, while `SPYD` equal-weights the 80 highest-yielding S&P 500 stocks. Switching monthly between them tests whether rotating between quality and raw yield beats holding them statically.

## Result

From `2012-09-05` to `2026-12-24` (3,597 trading days), `schd-spyd-quality-vs-raw-yield-switch` returned +4.88%/yr at 11.02% volatility (Sharpe +0.318, Sortino +0.434, max drawdown −25.40%, DSR 0.885), earning a `rejected` verdict. While it reduced max drawdown versus equal-weight `{SCHD, SPYD}` (−25.40% vs. −40.21%) across 15 trades while invested 78.5% of days, it lagged equal weight badly on return (+4.88% vs. +10.75%/yr) and Sharpe (+0.318 vs. +0.647).

## Caveats

- `SCHD` and `SPYD` share a +0.906 daily correlation, leaving little true diversification for a momentum switch to exploit.
- Neither ETF is a UK HMRC reporting fund, so switching converts compounding equity gains into taxed offshore income.
