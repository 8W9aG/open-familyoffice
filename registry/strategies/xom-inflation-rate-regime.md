## In brief

- **Claim:** Rising 10-year Treasury yields align with inflation regimes where negative-bond-beta `XOM` outperforms (Jones and Kaul, 1996).
- **Rule:** Weekly, hold `XOM` at 20% target vol when `DGS10` exceeds its 63-day mean and 126-day `XOM` return is positive; else bills.
- **Result:** +1.93%/yr, Sharpe −0.185, DD −54.3%, DSR 0.069 over 16,223 days; rejected.

## Thesis

`XOM` carries a negative beta to U.S. aggregate bonds (`AGG` beta −0.36 ± 0.24) because inflation and energy shocks lift both nominal Treasury yields and upstream realizations. Holding `XOM` only when 10-year yields (`DGS10`) sit above their 63-day moving average tests whether rising-rate regimes isolate `XOM`'s inflation-hedge premium.

## Result

From `1962-07-10` to `2026-12-23` (16,223 trading days), `xom-inflation-rate-regime` returned +1.93%/yr at 10.6% volatility (Sharpe −0.185, max drawdown −54.3%, DSR 0.069), trailing buy-and-hold `XOM` (+11.58%/yr, Sharpe +0.409, max drawdown −63.6%). Out of sample after 1991, Sharpe collapsed to +0.001 versus +0.538 for buy-and-hold. It held `XOM` 32.5% of days across 208 trades and failed DSR, StepM, excess-return, drawdown, and trading-speed checks.

## Caveats

- Filtering for rising yields over 64 years missed much of `XOM`'s compounding during the 1982–2014 disinflationary bull market when nominal yields trended lower.
- Yield spikes late in tightening cycles often precede recessions and crude demand slumps, leaving the rule exposed right before drawdowns.
