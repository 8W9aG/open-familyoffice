## In brief

- **Claim:** Buying `JNJ` after sharp 5-day selloffs (`< -4%`) inside a 200-day uptrend captures overreactions to recall and litigation shocks (Jarrell and Peltzman, 1985).
- **Rule:** Daily, hold `JNJ` at 15% target vol when 5-day return is below `-4%` and 200-day return is positive; else bills.
- **Result:** +2.84%/yr, Sharpe −0.424, DD −23.13%, DSR 0.000 over 16,152 days; rejected.

## Thesis

Product recalls, FDA probes and talc headlines trigger sudden multi-day selloffs in `JNJ` despite durable off-balance-sheet R&D value (Chan, Lakonishok and Sougiannis, 2001). Buying sharp 5-day dips inside a long-term uptrend tests whether `JNJ` exhibits tradable short-horizon mean reversion after costs.

## Result

From `1962-10-18` to `2026-12-23` (16,152 trading days), `jnj-recall-shock-reversion` returned +2.84%/yr at 4.00% volatility (Sharpe −0.424, Sortino −0.574, max drawdown −23.13%, DSR 0.000), earning a `rejected` verdict. Entering on only 4.3% of days across 285 short trades underperformed Treasury bills and `JNJ` buy-and-hold (+14.18%/yr, Sharpe +0.484, max drawdown −50.97%), consistent with `JNJ`'s positive `+0.038` lag-1 autocorrelation and multi-day litigation follow-through.

## Caveats

- High trade count (285 trades) over tiny exposure (4.3% of days) lets transaction costs and bid-ask friction erase gross bounce gains.
- Positive lag-1 autocorrelation (`+0.038`, 4.75 SE) means sharp `JNJ` drops tend to follow through before stabilizing rather than snapping back immediately.
