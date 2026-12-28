# JPM versus TLT duration-hedge barbell

## In brief

- **Claim:** Rotating between deposit-hedged `JPM` and long-duration Treasuries (`TLT`) harvests `JPM`'s negative bond beta (-0.85 to `AGG`) across rate cycles.
- **Rule:** Each month hold the stronger of `JPM` or `TLT` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 12% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +5.34%/yr net, Sharpe +0.17, max drawdown -41.6% versus 1/N Sharpe +0.36 over 1981–2026; rejected.

## Thesis

Drechsler, Savov and Schnabl (2021) (`docs/literature/banking-on-deposits-maturity-transformation.md`) show that retail deposit franchises hedge bank asset duration, while `docs/tickers/JPM.md` documents a -0.85 beta for `JPM` against `AGG`. Pairing `JPM` with `TLT` via dual momentum tests whether bank equity and long Treasuries alternate cleanly across tightening and easing cycles.

## Result

The strategy is `rejected` across 11,588 trading days (`1981-01-05` to `2026-12-24`). It returned +5.34%/yr net with 11.22% volatility, a net Sharpe of +0.172, and a -41.56% maximum drawdown, trailing `1/N` (+10.19%/yr, Sharpe +0.346, -74.92% drawdown). It failed DSR (0.879 vs. 0.95), StepM, excess-after-costs, and post-2015 OOS (+0.40 vs. +0.81), with an FF5+momentum alpha of -1.75% ± 1.56% ($R^2 = 14.8\%$). Costs took 5% of gross Sharpe. Two structural frictions hurt performance: `TLT` only listed in 2002 (leaving 21 years as single-asset `JPM` trend), and `TLT`'s 2022–2024 bear market offered no refuge when inflation hit both stocks and bonds.
