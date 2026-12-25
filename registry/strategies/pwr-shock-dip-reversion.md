## In brief

- **Claim:** Buying `PWR` after sharp 5-day selloffs in uptrends tests whether contractor pullbacks snap back or follow through (Rajgopal, Shevlin and Venkatachalam, 2003).
- **Rule:** Daily, hold `PWR` at 25% target vol when 5-day return is below −6% and 200-day return is positive; else bills.
- **Result:** −0.39%/yr, Sharpe −0.370, DD −47.23%, DSR 0.025 over 7,059 days; rejected.

## Thesis

`PWR` combines 49.77% volatility with positive lag-1 autocorrelation (+0.026) and heavy left-tail skew (−1.17). Buying 5-day drops worse than −6% inside 200-day uptrends tests whether short-term contractor shocks mean-revert or continue downward.

## Result

From `1998-12-01` to `2026-12-23` (7,059 trading days), `pwr-shock-dip-reversion` lost money in nominal terms at −0.39%/yr and 6.44% volatility (Sharpe −0.370, Sortino −0.499, max drawdown −47.23%, DSR 0.025), earning a `rejected` verdict. Across 163 trades (5.0% in market), it severely trailed both Treasury bills and buy-and-hold `PWR` (+15.12%/yr, Sharpe +0.494). Post-1999 OOS Sharpe stayed flat at −0.000 versus +0.523 for buy-and-hold.

## Caveats

- Positive lag-1 autocorrelation and project-guidance air-pockets (including −68.05% on `2002-07-02` and −28.50% on `2015-10-16`) punish dip buying.
- Exposure-null (`p = 0.992`) confirms short-horizon reversion fails completely on `PWR`.
