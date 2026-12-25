## In brief

- **Claim:** Monthly momentum switching between `LLY` and `XBI` exploits regime dispersion between mega-cap pharma and small-cap biotech (Cho, Singh and Lo, 2024).
- **Rule:** Monthly, hold the stronger of `LLY` or `XBI` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +9.15%/yr, Sharpe +0.370, DD −37.20%, DSR 0.997 over 13,547 days; candidate.

## Thesis

Singh et al. (2022) and Cho, Singh and Lo (2024) document that early-stage biotech stocks exhibit up to four times larger event swings than large pharmaceutical sponsors. Monthly switching between `LLY` and equal-weight `XBI` tests whether rotating along the biopharma size spectrum captures commercial-scale trends while sidestepping small-biotech financing winters.

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `lly-xbi-megacap-vs-small-biotech-switch` returned +9.15%/yr at 13.73% volatility (Sharpe +0.370, Sortino +0.537, max drawdown −37.20%, DSR 0.997), earning a `candidate` verdict. It failed StepM and excess-over-benchmark checks. Across 40 trades (70.1% time in market), it cut maximum drawdown by 24.2 percentage points versus equal-weight `{LLY, XBI}` (−37.20% vs. −61.35%). In the post-2022 out-of-sample window (999 trading days), it posted a +1.449 Sharpe versus +1.134 for equal weight.

## Caveats

- Before `XBI` listed in February 2006, the rule held `LLY` or three-month Treasury bills alone.
- Post-2022 out-of-sample outperformance coincides with Lilly's historic incretin boom while rate hikes depressed small-cap biotech.
