## In brief

- **Claim:** Falling 10-year Treasury yields lift bond-like dividend equities such as `KO` (Baker and Wurgler, 2012).
- **Rule:** Weekly, hold `KO` at 20% target vol when `DGS10` sits below its 63-day mean and 126-day `KO` return is positive; else bills.
- **Result:** +3.91%/yr, Sharpe −0.009, DD −33.1%, DSR 0.471 over 16,223 days; rejected.

## Thesis

Baker and Wurgler (2012) show that large, mature, dividend-paying stocks comove with government bonds, and `KO` carries a +0.16 `AGG` beta and a −0.095 65-year daily correlation with `DGS10` changes. Holding `KO` only when 10-year yields sit below their 63-day mean tests whether bond-proxy rate timing beats passive `KO`.

## Result

From `1962-07-10` to `2026-12-23` (16,223 trading days), `ko-bond-proxy-rate-regime` returned +3.91%/yr at 10.6% volatility (Sharpe −0.009, max drawdown −33.1%, DSR 0.471), far behind buy-and-hold `KO` (+12.51%/yr, Sharpe +0.427, max drawdown −68.4%). Out of sample after 2005, Sharpe improved to +0.559, yet full-sample net return fell below the Treasury bill rate across 33.8% time in market, failing DSR, StepM, and excess-return checks.

## Caveats

- `KO`'s pricing power allowed it to compound during secular rising-rate eras (1962–1981 and 2022, when `KO` gained +10.61% while Treasury yields surged); a falling-yield filter locks the rule out of those gains.
- Daily yield correlation (−0.095) reflects short-term discount-rate noise rather than a tradable multi-month timing signal.
