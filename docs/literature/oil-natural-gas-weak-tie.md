# The Weak Tie Between Natural Gas and Oil Prices

**Citation.** David J. Ramberg (Massachusetts Institute of Technology) and John E. Parsons (Massachusetts Institute of Technology). "The weak tie between natural gas and oil prices". *The Energy Journal* 33(2), April 2012, pp. 13–36. [doi.org/10.5547/01956574.33.2.2](https://doi.org/10.5547/01956574.33.2.2).

**Status.** **Used.** Motivates the oil-versus-gas spread analysis for `LNG` in `docs/tickers/LNG.md`, plus `lng-oil-gas-spread-regime` and `lng-ng-commodity-divergence`.

**Read.** Read on 2026-12-24 from the published abstract and MIT Center for Energy and Environmental Policy Research summary. The publisher gates the full journal PDF, so vector error-correction coefficients were not inspected verbatim.

## Summary

**Claim.** Crude oil and U.S. natural gas prices exhibit statistical cointegration over long samples. However, the tie shifts across regimes and leaves large short-horizon volatility unexplained.

**Method.**

- **Price series.** Tests weekly and monthly WTI crude oil and Henry Hub natural gas spot and futures prices across multiple U.S. energy market regimes.
- **Econometric framework.** Estimates conditional vector error-correction models with structural break tests and out-of-sample forecast confidence bands.
- **Regime comparison.** Measures how the long-run oil-to-gas ratio shifts across pre-shale and post-shale supply environments.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Long-run cointegration | Statistically present but unstable | Equilibrium ratio shifts across decades |
| Short-term explanatory power | Low for natural gas | Weather and storage dominate short-run gas moves |
| Forecast error bands | Exceptionally wide | Oil-indexed formulas fail as short-run gas predictors |
| Structural break driver | North American shale supply | Depressed Henry Hub relative to global oil parity |

## Where the claims go beyond the evidence

- **Post-2012 export linkage:** The 2012 study predates large-scale U.S. LNG exports, which began in 2016 and partially re-linked Gulf Coast gas to global oil-indexed LNG benchmarks.
- **Equity transmission:** A wide oil-to-gas spread improves U.S. LNG export margins in theory, but contracted liquefaction fees can mute that spread in realized equity earnings.
- **Futures roll costs:** Trading natural gas or oil futures directly involves steep seasonal contango that spot price series do not capture.

## Use in this repo

- **LNG export arbitrage foundation:** Explains the structural Henry Hub discount against global crude oil in `docs/tickers/LNG.md`. That gap enabled Cheniere Energy (`LNG`) to pivot from import regasification to exports.
- **Testable strategies:** Motivates testing whether wide `CL`-to-`NG` spreads or `LNG`-versus-`NG` divergence predict `LNG` equity returns (`lng-oil-gas-spread-regime`, `lng-ng-commodity-divergence`).
