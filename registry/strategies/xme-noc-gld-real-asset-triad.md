# XME, NOC, and GLD metals-defense-gold real-asset triad

## In brief

- **Claim:** Pairing `XME`, `NOC`, and `GLD` under trend-filtered inverse-volatility weighting delivers durable multi-decade compounding at low market beta.
- **Rule:** Monthly hold tickers with positive 200-day return, weighted by inverse 63-day volatility to a 12% volatility target.
- **Result:** 1982-11-02 to 2026-12-30: +9.03%/yr, 11.47% vol, Sharpe +0.48, max drawdown -32.42%; candidate.

## Thesis

Grounded in Brennan and Schwartz (1985), Cuddington and Jerrett (2008), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Combining cyclical metals producers (`XME`), sovereign defense cash flows (`NOC`), and physical gold (`GLD`) diversifies industrial super-cycle busts across a 44-year historical span.

## Evidence

Over 11,128 bars (`1982-11-02` to `2026-12-30`), the strategy compounded at `+9.03%/yr` with `11.47%` volatility, Sharpe `+0.48`, and max drawdown `-32.42%`, beating `1/N` buy-and-hold on both Sharpe and drawdown (`+10.19%/yr`, Sharpe `+0.35`, max drawdown `-70.26%`). It is the only strategy in the ten-strategy `XME` suite to pass both DSR (`0.999` vs `0.95`) and StepM at 10% FWER. Post-2015 out-of-sample Sharpe reached `+0.75` (vs `+0.92` for `1/N`). Under FF5 plus momentum, market beta was `+0.251 ± 0.012` ($R^2 = 0.144$) with `+2.00% ± 1.66%` alpha and mean gross exposure `0.51` (`78.6%` in market).

## Next

Prioritize `xme-noc-gld-real-asset-triad` as the strongest statistically validated `candidate` in the `XME` suite.
