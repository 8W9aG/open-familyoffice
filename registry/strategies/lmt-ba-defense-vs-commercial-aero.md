## In brief

- **Claim:** Switching monthly between sovereign defense prime `LMT` and commercial airliner manufacturer `BA` harvests structural divergence between war budgets and civil aviation (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LMT` or `BA` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** Sharpe +0.45 against +0.35 for 1/N from 1962 to 2026, with a drawdown of 61% against 92%; candidate.

## Thesis

`LMT` and `BA` correlate at only 0.40 daily since 2010 because commercial aviation downturns (post-9/11, 737 MAX groundings, COVID-19, 2024 production setbacks) rarely coincide with defense-budget troughs. Monthly dual momentum tests whether rotating between the two compounds faster and avoids single-name disasters across 64 years.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `lmt-ba-defense-vs-commercial-aero` returned +11.96%/yr at 18.52% volatility (Sharpe +0.454, max drawdown −61.41%, DSR 1.000), earning a `candidate` verdict and passing both StepM and `after the source`. It beat `1/N` on annual return (+11.96% vs +11.55%), full-sample Sharpe (+0.454 vs +0.353), maximum drawdown (−61.41% vs −92.03%), and post-2013 OOS Sharpe (+0.743 vs +0.504; exposure null `p = 0.084`).

## Caveats

- Still misses the 5% exposure-null threshold (`p = 0.084`) and `excess after costs and tax` after UK tax drag.
- Outperformance depends on sustained multi-year regime divergence between defense procurement and commercial jet cycles.
