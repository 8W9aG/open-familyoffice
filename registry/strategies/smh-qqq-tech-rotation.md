## In brief

- **Claim:** Rotating between `SMH` and `QQQ` sidesteps semiconductor inventory busts while staying invested in broad technology (Moskowitz and Grinblatt, 1999; Da and Shive, 2018).
- **Rule:** Monthly, hold the stronger of `SMH` or `QQQ` by 126-day return at 20% target vol when its 200-day return is positive; else bills.
- **Result:** +7.90%/yr, Sharpe +0.445, DD −33.24%, DSR 0.990 over 6,784 days; candidate.

## Thesis

Because ETF arbitrage drives tight comovement across chipmakers (Da and Shive, 2018), diversification inside semiconductors breaks down during capex contractions. Rotating monthly between `SMH` and `QQQ` with a 200-day trend gate tests whether shifting into broader Nasdaq-100 platform tech protects capital during silicon busts.

## Result

From `2000-01-04` to `2026-12-23` (6,784 trading days), `smh-qqq-tech-rotation` returned +7.90%/yr at 17.68% volatility (Sharpe +0.445, Sortino +0.624, max drawdown −33.24%, DSR 0.990), earning a `candidate` verdict. It beat equal-weight `{SMH, QQQ}` on Sharpe (+0.445 vs. +0.385), beat it out of sample (+0.568 vs. +0.454), and slashed maximum drawdown by 51.0 percentage points (−33.24% vs. −84.24%) across 19 trades while invested 75.6% of days.

## Caveats

- `SMH` and `QQQ` still share a +0.856 full-sample daily correlation (+0.924 in 2026), so broad tech bear markets force the rule into bills.
- Net alpha did not reject zero under StepM despite beating the benchmark on Sharpe.
