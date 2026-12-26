## In brief

- **Claim:** Monthly dual-momentum rotation between high-dividend equities (`SPYD`) and high-yield corporate bonds (`HYG`) captures income-seeking flows across equities and credit (Daniel, Garlappi, and Xiao, 2021).
- **Rule:** Monthly, hold the stronger of `SPYD` or `HYG` by 126-day return at 12% target vol when its 200-day return is positive, else bills.
- **Result:** +2.21%/yr, Sharpe +0.133, DD −35.43%, DSR 0.718 over 4,754 days; rejected.

## Thesis

Daniel, Garlappi, and Xiao (2021) document reaching-for-income flows into both high-dividend stocks and high-yield corporate bonds (+0.695 daily correlation between `SPYD` and `HYG`). Rotating monthly between them under a 200-day trend filter tests whether shifting from equities to credit during dividend-cut regimes improves risk-adjusted returns.

## Result

From `2008-02-04` to `2026-12-24` (4,754 trading days), `spyd-hyg-income-credit-switch` returned +2.21%/yr at 8.27% volatility (Sharpe +0.133, Sortino +0.179, max drawdown −35.43%, DSR 0.718), earning a `rejected` verdict. Across 14 trades (66.0% invested), it failed DSR (0.718 < 0.95), matched 1/N's max drawdown (−35.43% vs. −35.08%), and trailed 1/N on return (+2.21% vs. +5.31%/yr) and Sharpe (+0.133 vs. +0.358).

## Caveats

- High-dividend equities and high-yield credit sell off together during liquidity crises, so switching between them does not protect against tail risk.
- Post-2016 out-of-sample Sharpe (+0.221) trailed static 1/N (+0.499) by more than half.
