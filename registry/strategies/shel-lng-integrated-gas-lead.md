## In brief

- **Claim:** Conditioning `SHEL` on Cheniere Energy (`LNG`) momentum captures global liquefied natural gas demand cycles (Moskowitz and Grinblatt, 1999).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 63-day `LNG` return and 126-day `SHEL` return are both positive; else bills.
- **Result:** −0.63%/yr, Sharpe −0.196, DD −66.39%, DSR 0.133 over 8,169 days; rejected.

## Thesis

Shell is the world's largest LNG trader and expanded its gas supply chain through the 2026 ARC Resources acquisition and LNG Canada Phase 2. Using pure-play US LNG exporter Cheniere (`LNG`) as a 63-day demand-lead filter tests whether gas-export strength predicts `SHEL` returns.

## Result

From `1994-07-12` to `2026-12-23` (8,169 trading days), `shel-lng-integrated-gas-lead` returned −0.63%/yr at 12.01% volatility (Sharpe −0.196, max drawdown −66.39%, DSR 0.133), earning a `rejected` verdict. It trailed buy-and-hold `SHEL` (+8.03%/yr, Sharpe +0.341, max drawdown −67.76%) while invested 41.3% of days, with post-1995 out-of-sample Sharpe of −0.038.

## Caveats

- Before Cheniere launched US LNG exports in 2016, `LNG` behaved as a leveraged speculative project developer rather than a global gas benchmark.
- Exposure-null testing (`p = 1.000`) confirms that `LNG` momentum adds no timing value for `SHEL`.
