## In brief

- **Claim:** Dual-momentum rotation between `SOXX` and `TLT` exploits their −0.232 daily correlation to protect capital during semiconductor busts (Moskowitz, Ooi and Pedersen, 2012).
- **Rule:** Monthly, hold the stronger of `SOXX` or `TLT` by 126-day return at 20% target vol when positive; else bills.
- **Result:** +10.37%/yr, Sharpe +0.578, DD −41.68%, DSR 0.998 over 6,263 days; candidate.

## Thesis

Semiconductor equities (`SOXX`) and long-duration U.S. Treasuries (`TLT`) exhibit a −0.232 full-sample daily correlation from 2002 to 2026. Monthly dual momentum lets the book ride silicon booms while rotating into `TLT` during growth recessions and into three-month bills during simultaneous equity-bond selloffs like 2022.

## Result

From `2002-02-04` to `2026-12-23` (6,263 trading days), `soxx-equity-bond-risk-parity` returned +10.37%/yr at 18.07% volatility (Sharpe +0.578, max drawdown −41.68%, DSR 0.998), earning a `candidate` verdict and passing StepM. It beat equal-weight `1/N` `{SOXX, TLT}` (+10.50%/yr, Sharpe +0.507, max drawdown −51.26%) by +0.071 Sharpe with 9.6 percentage points less drawdown while staying invested 84.1% of days. Post-2009 out-of-sample Sharpe rose to +0.803.

## Caveats

- The `SOXX`–`TLT` correlation shifted toward zero (−0.015 in 2026) during inflation-driven rate shocks, weakening bonds' hedge value when inflation spikes.
- Monthly rebalancing reacts slowly to sudden single-week reversals like Q4 2026.
