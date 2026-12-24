## In brief

- **Claim:** Holding `JNJ` when it outperforms high-beta biotech (`XBI`) captures defensive healthcare inflows during risk-off pharma regimes (Koijen, Philipson and Uhlig, 2016).
- **Rule:** Weekly, hold `JNJ` at 15% target vol when `JNJ` 126-day return beats `XBI` and is positive; else bills.
- **Result:** +2.55%/yr, Sharpe +0.154, DD −29.76%, DSR 0.756 over 5,122 days; rejected.

## Thesis

Large-cap pharma (`JNJ`) and equal-weight biotech (`XBI`) share FDA and healthcare-policy exposure but sit at opposite ends of the financing-risk spectrum. Conditioning `JNJ` exposure on positive 126-day relative strength versus `XBI` tests whether defensive rotation inside healthcare beats buy-and-hold.

## Result

From `2006-08-15` to `2026-12-23` (5,122 trading days), `jnj-biotech-dispersion-regime` returned +2.55%/yr at 7.38% volatility (Sharpe +0.154, Sortino +0.208, max drawdown −29.76%, DSR 0.756), earning a `rejected` verdict. Spending 72.1% of days in Treasury bills across 60 trades forfeited most of `JNJ` buy-and-hold's return (+9.71%/yr, Sharpe +0.554, max drawdown −34.58%). Pre-2012 Sharpe beat buy-and-hold (+0.612 vs +0.350), but post-2012 OOS fell to +0.317 (vs +0.791).

## Caveats

- `XBI` begins in February 2006, restricting the sample to 20 years.
- Biotech booms repeatedly pushed `JNJ` into bills even while `JNJ` compounded steadily; exposure-null fails (`p = 0.820`).
