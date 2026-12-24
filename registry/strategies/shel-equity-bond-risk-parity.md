## In brief

- **Claim:** Rotating monthly between `SHEL` and `TLT` pairs energy inflation sensitivity with Treasury duration during recessions (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Monthly, hold the stronger of `SHEL` or `TLT` by 126-day return when positive at 20% target vol; else bills.
- **Result:** +6.11%/yr, Sharpe +0.253, DD −37.32%, DSR 0.950 over 10,639 days; rejected.

## Thesis

`SHEL` and `TLT` exhibit a −0.252 daily return correlation over 1995–2026. Rotating monthly into the stronger asset when its 126-day return is positive seeks equity-bond crisis diversification while avoiding prolonged drawdowns in both assets.

## Result

From `1984-10-02` to `2026-12-23` (10,639 trading days), `shel-equity-bond-risk-parity` returned +6.11%/yr at 17.24% volatility (Sharpe +0.253, max drawdown −37.32%, DSR 0.950), narrowly missing the 0.95 DSR threshold and earning a `rejected` verdict. It trailed the `1/N` benchmark (+12.37%/yr, Sharpe +0.441, max drawdown −36.04%) and stayed invested 79.1% of days. Post-2009 out-of-sample Sharpe was +0.325 versus +0.464 for the benchmark.

## Caveats

- `TLT` starts in July 2002, so the 1984–2002 window trades only `SHEL` and bills, inheriting Yahoo Finance's pre-1994 `SHEL` splice distortion.
- Exposure-null testing (`p = 1.000`) confirms that the rule does not beat random exposure with matching time in market.
