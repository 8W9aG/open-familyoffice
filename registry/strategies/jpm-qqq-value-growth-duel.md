# JPM versus QQQ bank-tech barbell

## In brief

- **Claim:** Rotating between deposit-hedged banking (`JPM`) and long-duration technology growth (`QQQ`) exploits opposing sensitivities to interest-rate and value-growth cycles.
- **Rule:** Each month hold the stronger of `JPM` or `QQQ` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 14% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +7.17%/yr net, Sharpe +0.30, max drawdown -28.2% versus 1/N Sharpe +0.44 and -77.8% drawdown over 1981–2026; candidate.

## Thesis

Drechsler, Savov and Schnabl (2021) (`docs/literature/banking-on-deposits-maturity-transformation.md`) show that `JPM`'s deposit franchise hedges duration, whereas `QQQ` carries heavy long-duration growth exposure. Monthly dual momentum between `JPM` and `QQQ` tests whether pairing two high-dispersion leaders across opposing rate regimes improves crisis protection and risk-adjusted returns.

## Result

Over 11,588 trading days (`1981-01-05` to `2026-12-24`), the strategy earned `candidate` status with +7.17%/yr net, 13.12% volatility, a net Sharpe of +0.298, and a -28.16% maximum drawdown — the lowest drawdown among all full-history `JPM` strategies, cutting `1/N`'s -78.23% drawdown by 64%. It cleared DSR (0.978 vs. 0.95) and trading speed (costs took 8% of gross Sharpe), with an FF5+momentum alpha of -1.37% ± 1.61% ($R^2 = 35.5\%$). However, it trailed `1/N` on Sharpe (+0.298 vs. +0.434), failed StepM and excess-after-costs, and lagged `1/N` after 2015 (+0.68 vs. +1.04 Sharpe).
