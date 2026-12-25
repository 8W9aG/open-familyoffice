## In brief

- **Claim:** Buying `LLY` after sharp weekly sell-offs inside a primary uptrend captures short-horizon overreaction reversion (Lehmann, 1990).
- **Rule:** Weekly, hold `LLY` at 15% target vol when its 200-day return is positive and its trailing 5-day return is below −4%, else bills.
- **Result:** +4.33%/yr, Sharpe −0.029, DD −15.30%, DSR 0.416 over 13,552 days; rejected.

## Thesis

`LLY` displays heavy tails (kurtosis 17.60) and frequent single-session earnings or trial drops of −10% to −14%. This weekly rule tests whether sharp 5-day pullbacks during an uptrend mean-revert or instead exhibit post-event continuation as documented by Singh et al. (2022) for negative clinical outcomes.

## Result

From `1973-03-27` to `2026-12-24` (13,552 trading days), `lly-post-drop-reversion` returned +4.33%/yr at 4.35% volatility (Sharpe −0.029, Sortino −0.041, max drawdown −15.30%, DSR 0.416), earning a `rejected` verdict. It failed DSR, StepM, and excess-over-benchmark checks. Across 150 trades and just 6.1% time in market, the strategy barely kept pace with three-month Treasury bills and massively trailed buy-and-hold `LLY` (+13.53%/yr, Sharpe +0.427). The result confirms that sharp weekly drops in `LLY` do not reliably snap back within one week.

## Caveats

- Near-zero unconditional autocorrelation (+0.022 at lag 1 and +0.008 at lag 5) leaves no structural short-horizon mean-reversion edge to cover spreads and tax.
- Spending 93.9% of days in Treasury bills converts an equity growth compounder into a cash-like return stream with negative excess Sharpe.
