# Correlations and Volatility Spillovers Between Oil, Clean Energy, and Technology

**Citation.** Perry Sadorsky (Schulich School of Business, York University). "Correlations and volatility spillovers between oil prices and the stock prices of clean energy and technology companies." *Energy Economics*, Vol. 34, No. 1, January 2012, pp. 248–255. DOI: `https://doi.org/10.1016/j.eneco.2011.03.006`.

**Status.** **used** — Establishes that clean-energy equities correlate far more closely with technology stocks than with crude oil prices, with time-varying correlations. It motivates `docs/tickers/GRID.md` and relative-strength duels pairing `GRID` against `QQQ`, `SMH`, and `VGT`.

**Read.** Read on 2026-12-28 through the published journal abstract, RePEc bibliographic record, and indexed empirical summaries. Model rankings and the average crude-oil hedge ratio come from indexed summaries. Full multivariate GARCH parameter tables were not read verbatim.

## Summary

- **Claim.** Clean-energy equity returns co-move much more strongly with technology stock prices than with crude oil prices, and cross-market correlations change over time.
- **Method.** The author fits four multivariate GARCH models (BEKK, diagonal, constant correlation, and dynamic correlation) to daily returns of clean-energy, technology, and crude oil. The study evaluates model fit, dynamic conditional correlations, volatility spillovers, and optimal hedge ratios.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Best-fitting volatility model | Comparison of BEKK, Diagonal, CCC, and DCC GARCH | Dynamic Conditional Correlation (DCC) fits best |
| Dominant equity co-movement | Clean energy vs. technology and crude oil | Clean energy correlates far more strongly with technology than oil |
| Optimal oil hedge ratio | Average dynamic hedge for \$1 long clean energy | Roughly \$0.20 short crude oil futures |
| Correlation stability | Time-varying conditional correlations | Correlations shift dynamically with macro and market shocks |

## Where the claims go beyond the evidence

- **Early clean-energy era.** The sample covers pre-2012 solar and wind firms, before grid-scale electrification, utility-scale transformers, and AI data-center power demand reshaped clean-edge indexes.
- **Unpriced trading costs.** Optimal daily GARCH hedge ratios ignore transaction costs, bid-ask spreads, and futures roll costs that erode dynamic hedging in practice.
- **Narrow asset set.** The three-asset system omits interest rates, industrial capex cycles, and broad equity volatility, which can drive both technology and clean-energy stocks together.

## Use in this repo

- **Explains `GRID`'s equity-factor tilt.** Even though `GRID` carries a "Clean Edge" label, its industrial and electrical-equipment holdings track broad equity and technology capex cycles rather than crude oil.
- **Motivates tech-vs-grid rotation.** Clean-energy and grid stocks share growth-factor beta with `QQQ`, `SMH`, and `VGT` while diverging during rate shifts. Relative-strength duels test when physical grid infrastructure beats silicon and software.
