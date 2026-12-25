## In brief

- **Claim:** Blending `JNJ` and long US Treasuries (`TLT`) by inverse volatility exploits `JNJ`'s low beta and negative bond correlation (Baker and Wurgler, 2012).
- **Rule:** Monthly, hold `{JNJ, TLT}` assets with positive 200-day return, inverse-vol weighted at 12% target vol; else bills.
- **Result:** +7.50%/yr, Sharpe +0.292, DD −31.12%, DSR 0.990 over 16,141 days; candidate.

## Thesis

`JNJ` exhibits a `-0.175` full-sample daily return correlation with `TLT` alongside a `0.53` SPY beta. Pairing defensive healthcare cash flows with long-duration Treasuries via inverse-volatility weighting and a 200-day trend filter tests whether bond diversification dampens equity crashes and inflation shocks alike.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `jnj-equity-bond-risk-parity` returned +7.50%/yr at 10.89% volatility (Sharpe +0.292, Sortino +0.427, max drawdown −31.12%, DSR 0.990), earning a `candidate` verdict. It trailed `1/N` (+13.02%/yr, Sharpe +0.448, max drawdown −50.97%) on full-sample Sharpe, but cut maximum drawdown by 19.9 percentage points and beat `1/N` pre-2010 (Sharpe +0.729 vs +0.668) before post-2010 OOS slipped to +0.556 (vs +0.743) across 50 trades (75.7% in market).

## Caveats

- `TLT` begins in July 2002, so the 1962–2002 span holds `JNJ` and bills only.
- In 2026, `JNJ`'s daily correlation with `TLT` flipped positive to `+0.165`, reducing diversification during bond selloffs; exposure-null fails (`p = 0.993`).
