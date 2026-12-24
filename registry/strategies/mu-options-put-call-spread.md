# Micron standalone options put-call IV spread

## In brief

- **Claim:** Holding `MU` weekly only when matched-strike call IV exceeds put IV and call volume dominates beats buy-and-hold.
- **Rule:** Hold `MU` long when `iv_spread > 0` and `cp_vol_ratio > 0.50` in `alpha-vantage-options`, else bills.
- **Result:** Sharpe +0.07 against `MU`'s +0.94 from 2021 to 2026, with a drawdown of 44.8% against 57.7%; rejected.

## Thesis

- **Claim:** Holding `MU` weekly only when matched-strike call implied volatility exceeds put implied volatility (`iv_spread > 0`) and call option volume exceeds put option volume (`cp_vol_ratio > 0.50`) outperforms buy-and-hold `MU` on risk-adjusted return over 2021–2026.
- **Mechanism:** Cremers and Weinbaum (2010) show that informed traders express directional views in liquid equity options, driving call IV above put IV ahead of positive returns and put IV above call IV ahead of selloffs. Requiring bullish call-volume confirmation filters noisy weekly snapshots.
- **Sources:** Cremers and Weinbaum (2010), *Deviations from Put-Call Parity and Stock Return Predictability* (`docs/literature/put-call-parity-deviations.md`, sample end 2005, published 2010), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `MU`. Hold `MU` 100% long when `series(alpha-vantage-options.MU, iv_spread) > 0` and `series(alpha-vantage-options.MU, cp_vol_ratio) > 0.50`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to sidestep deep options-stress drawdowns and beat `MU` buy-and-hold Sharpe. Refuted if weekly options-gate turnover and cash drag trail `MU` or fail DSR.

## Result

- **Outcome (`rejected`, DSR 0.564):** Over 2021-01-12 to 2026-12-22 (1,494 bars, only 370 in market), the rule returned **+1.0%/yr** net of costs and before UK tax at 28.6% volatility (**Sharpe +0.07**, max drawdown **−44.8%**) against `MU`'s +47.5%/yr (Sharpe +0.94, max drawdown −57.7%).
- **Thesis evaluation:** Refuted. Combining an un-demeaned `iv_spread > 0` gate with `cp_vol_ratio > 0.50` kept the book in bills 75% of the time, missing the 2024–2026 HBM rally while failing DSR (0.564 vs. 0.95). Relative z-score gating (`mu-sndk-options-iv-regime`) outperforms static level thresholds.
