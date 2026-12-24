## In brief

- **Claim:** Falling 10-year Treasury yields support leveraged, long-duration LNG infrastructure equity (Esty, 2004).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 126-day `LNG` return is positive and `DGS10` is below its 63-day mean; else bills.
- **Result:** +3.57%/yr, Sharpe +0.136, DD −38.8%, DSR 0.780 over 8,104 days; rejected.

## Thesis

Esty (2004) highlights high debt ratios in project-financed infrastructure. If `LNG` trades like a bond proxy because of its \$22.58B debt stack and 20-year fixed fees, holding it only when 10-year yields (`DGS10`) trend down should avoid rate-shock drawdowns.

## Result

From `1994-10-11` to `2026-12-22` (8,104 trading days), `lng-rate-regime-filter` earned +3.57%/yr at 13.8% volatility (Sharpe +0.136, max drawdown −38.8%, DSR 0.780). It stayed invested only 30.6% of days and failed DSR and StepM by a wide margin.

## Caveats

- The result refutes the bond-proxy hypothesis and aligns with `LNG`'s negative beta to `AGG` (−1.02 ± 0.36).
- Energy-supply and inflation shocks lift both 10-year yields and global LNG margins simultaneously, so requiring falling yields forced the rule into cash during `LNG`'s strongest 2021–2023 rally.
