## In brief

- **Claim:** Falling 10-year Treasury yields support high-duration semiconductor valuations during uptrends (Baker and Wurgler, 2012).
- **Rule:** Weekly, hold `SOXX` at 20% target vol when `DGS10` is below its 63-day mean and 126-day `SOXX` return is positive; else bills.
- **Result:** +5.32%/yr, Sharpe +0.379, DD −39.88%, DSR 0.971 over 6,271 days; candidate.

## Thesis

Growth equities with long-duration cash flows expand multiples when real and nominal yields decline and compress sharply during tightening shocks like 2022. Holding `SOXX` only when `DGS10` sits below its 63-day moving average inside a positive 126-day trend tests whether falling-rate gating improves risk-adjusted performance.

## Result

From `2002-01-23` to `2026-12-23` (6,271 trading days), `soxx-rate-relief-regime` returned +5.32%/yr at 11.39% volatility (Sharpe +0.379, max drawdown −39.88%, DSR 0.971), earning a `candidate` verdict. Post-2010 out-of-sample Sharpe reached +0.595. It cut maximum drawdown by 29.2 percentage points versus buy-and-hold `SOXX` (+13.49%/yr, Sharpe +0.526, max drawdown −69.06%) while invested only 30.6% of days, though it trailed buy-and-hold on net Sharpe and failed StepM.

## Caveats

- Because `SOXX` has near-zero aggregate bond beta (`AGG` beta −0.13), gating out rising-yield periods sits in cash for 69.4% of sessions and forfeits pro-cyclical expansion rallies.
- Like `ko-bond-proxy-rate-regime`, rate-direction gating is a blunt filter for equities whose earnings grow faster than discount rates.
