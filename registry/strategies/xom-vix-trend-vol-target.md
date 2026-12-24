## In brief

- **Claim:** Volatility-managed trend following avoids `XOM`'s macro-crisis crashes while keeping upside (Sadorsky, 1999; Moreira and Muir, 2017).
- **Rule:** Weekly, hold `XOM` at 20% target vol when 200-day `XOM` return is positive and `VIXCLS` is below 30; else bills.
- **Result:** +3.78%/yr, Sharpe +0.141, DD −43.7%, DSR 0.804 over 9,308 days; rejected.

## Thesis

`XOM` shows strong volatility clustering (lag-1 absolute autocorrelation 0.254), and Sadorsky (1999) links energy volatility shocks to weaker equity returns. Scaling `XOM` to a 20% volatility target only when its 200-day trend is positive and `VIXCLS` is under 30 tests whether crisis avoidance improves risk-adjusted returns.

## Result

From `1990-01-09` to `2026-12-23` (9,308 trading days), `xom-vix-trend-vol-target` returned +3.78%/yr at 14.6% volatility (Sharpe +0.141, max drawdown −43.7%, DSR 0.804), lagging buy-and-hold `XOM` (+10.25%/yr, Sharpe +0.434, max drawdown −63.6%). Out of sample after 2015, Sharpe was +0.205 against +0.512 for buy-and-hold. It stayed invested 63.2% of days across 85 trades and failed DSR, StepM, and excess-return checks.

## Caveats

- Unlike extreme-volatility energy equities such as `LNG` (94.7% volatility), `XOM` already runs near 23% annualized volatility with a 0.77 `SPY` beta, so capping volatility removes upside without preventing deep drawdowns.
- Exiting when `VIXCLS` exceeds 30 forces the rule into bills ahead of `XOM`'s strongest post-crisis rebounds in October 2008 and November 2020.
