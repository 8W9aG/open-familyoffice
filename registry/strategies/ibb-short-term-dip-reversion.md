## In brief

- **Claim:** Buying sharp weekly pullbacks inside an `IBB` uptrend tests short-horizon mean reversion (Lehmann, 1990).
- **Rule:** Weekly, hold `IBB` at 15% target vol when its 200-day return is positive and its 5-day return is below −3%, else bills.
- **Result:** +0.48%/yr, Sharpe −0.242, DD −25.35%, DSR 0.113 over 6,300 days; rejected.

## Thesis

`IBB` shows near-zero unconditional daily autocorrelation (−0.016 at lag 1 and −0.013 at lag 5). Testing a weekly −3% dip-buying rule inside a 200-day uptrend serves as a direct falsification test of short-term oversold reversion in biotechnology equities.

## Result

From `2001-12-11` to `2026-12-24` (6,300 trading days), `ibb-short-term-dip-reversion` returned +0.48%/yr at 5.15% volatility (Sharpe −0.242, Sortino −0.318, max drawdown −25.35%, DSR 0.113), receiving a `rejected` verdict. Across 79 trades and 6.6% time in market, the strategy underperformed Treasury bills and lagged buy-and-hold `IBB` (+8.38%/yr, Sharpe +0.387) across the full sample and post-1986 out-of-sample window (+0.126 vs. +0.460).

## Caveats

- Sharp 5-day drops in `IBB` often signal regime breaks or drug-pricing shocks rather than temporary liquidity air pockets.
- Spending 93.4% of days in cash while incurring 79 round-trip switches produced negative excess return after costs.
