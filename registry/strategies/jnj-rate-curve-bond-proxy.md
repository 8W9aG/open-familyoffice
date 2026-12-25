## In brief

- **Claim:** Holding `JNJ` only when 10-year Treasury yields (`DGS10`) fall avoids duration headwinds on bond-like dividend equities (Baker and Wurgler, 2012).
- **Rule:** Weekly, hold `JNJ` at 15% target vol when 63-bar `DGS10` return is negative and `JNJ` 126-day return is positive; else bills.
- **Result:** +4.49%/yr, Sharpe +0.029, DD −33.85%, DSR 0.593 over 16,223 days; rejected.

## Thesis

Baker and Wurgler (2012) show large, mature, dividend-paying stocks comove with government bonds and respond to yield-curve shifts. Restricting `JNJ` exposure to falling 10-year yield windows inside an uptrend tests whether avoiding rising-rate valuation compression improves risk-adjusted returns.

## Result

From `1962-07-10` to `2026-12-23` (16,223 trading days), `jnj-rate-curve-bond-proxy` returned +4.49%/yr at 8.36% volatility (Sharpe +0.029, Sortino +0.041, max drawdown −33.85%, DSR 0.593), earning a `rejected` verdict. Being invested only 30.8% of days across 171 trades barely beat three-month Treasury bills and lagged `JNJ` buy-and-hold (+13.91%/yr, Sharpe +0.474, max drawdown −50.97%). Post-2010 out-of-sample Sharpe was +0.467 (vs benchmark +0.786).

## Caveats

- `JNJ`'s full-sample daily correlation with `DGS10` changes is only `-0.077`, too weak to justify sitting out 69.2% of trading days.
- Fails DSR, StepM and exposure-null (`p = 0.995`).
