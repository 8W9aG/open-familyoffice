## In brief

- **Claim:** Buying `ASML` after sharp 5-day selloffs in uptrends exploits bullwhip air-pockets and negative lag-1 autocorrelation (Lee, Padmanabhan and Whang, 1997).
- **Rule:** Daily, hold `ASML` at 25% target vol when 5-day return is below −6% and 200-day return is positive; else bills.
- **Result:** +2.06%/yr, Sharpe −0.014, DD −32.55%, DSR 0.469 over 7,796 days; rejected.

## Thesis

`ASML` shows slightly negative lag-1 autocorrelation (−0.018) alongside extreme 48.19% volatility. Buying 5-day drops worse than −6% inside positive 200-day trends tests whether short-term bullwhip overreactions mean-revert profitably after transaction costs.

## Result

From `1996-01-02` to `2026-12-23` (7,796 trading days), `asml-bullwhip-dip-reversion` returned +2.06%/yr at 7.03% volatility (Sharpe −0.014, Sortino −0.021, max drawdown −32.55%, DSR 0.469), earning a `rejected` verdict. Across 194 trades (5.4% in market), it lost to Treasury bills and lagged buy-and-hold `ASML` (+22.11%/yr, Sharpe +0.619). Even post-1997 OOS Sharpe fell to +0.274 versus +0.605 for buy-and-hold.

## Caveats

- High turnover across 194 short-lived entries compounded execution drag while catching multi-day order-cut and export-control selloffs.
- Exposure-null (`p = 0.797`) confirms short-horizon dip buying fails on upstream semiconductor equipment stocks.
