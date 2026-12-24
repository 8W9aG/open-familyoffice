## In brief

- **Claim:** `SMH`'s negative lag-1 autocorrelation (−0.053) creates tradable short-horizon reversals after five-day dips in an uptrend (Ben-David et al., 2018; Brown et al., 2021).
- **Rule:** Daily, hold `SMH` at 20% target vol when 5-day `SMH` return is below −3% and 200-day return is positive; else bills.
- **Result:** −0.90%/yr, Sharpe −0.379, DD −36.50%, DSR 0.027 over 6,476 days; rejected.

## Thesis

`SMH` exhibits statistically significant negative lag-1 daily autocorrelation (−0.053, −4.4 SE), consistent with ETF arbitrage and non-fundamental flow pressure (Ben-David et al., 2018; Brown et al., 2021; Da and Shive, 2018). Buying five-day pullbacks below −3% inside a 200-day uptrend tests whether that statistical signature survives real-world costs and tax.

## Result

From `2001-03-23` to `2026-12-23` (6,476 trading days), `smh-lag1-arbitrage-reversion` returned −0.90%/yr at 7.70% volatility (Sharpe −0.379, Sortino −0.512, max drawdown −36.50%, DSR 0.027), earning a `rejected` verdict. It posted negative Sharpe both pre-2015 (−0.155) and post-2015 (−0.036) across 245 trades while invested just 9.3% of days, confirming that daily dip-buying on `SMH` loses money after spreads and UK tax.

## Caveats

- Five-day −3% dips inside a 200-day uptrend often cluster at the start of major sector reversals (such as Q4 2026) rather than benign one-day liquidity shocks.
- Frequent daily round trips compound bid-ask friction and realized capital-gains tax drag.
