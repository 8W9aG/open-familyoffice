# Towards a Worldwide Integrated Market? New Evidence on the Dynamics of U.S., European and Asian Natural Gas Prices

**Citation.** Raphaël Chiappini (University of Bordeaux), Yves Jégourel (University of Bordeaux), and Paul Raymond (University of Bordeaux). "Towards a worldwide integrated market? New evidence on the dynamics of U.S., European and Asian natural gas prices". *Energy Economics* 81, June 2019, pp. 545–565. [doi.org/10.1016/j.eneco.2019.04.020](https://doi.org/10.1016/j.eneco.2019.04.020).

**Status.** **Used.** Motivates the global LNG arbitrage and regional decoupling analysis in `docs/tickers/LNG.md`, plus `lng-oil-gas-spread-regime` and `lng-ng-storage-cycle`.

**Read.** Read on 2026-12-24 from the published abstract and HAL open-archive bibliographic record. The publisher gates the full journal PDF, so regime-specific adjustment parameters were not inspected verbatim.

## Summary

**Claim.** Expanding LNG trade strengthened linkages among European and Asian gas hubs. North American Henry Hub prices remain only partially integrated due to liquefaction and shipping boundaries.

**Method.**

- **Benchmark hubs.** Examines monthly and daily natural gas benchmarks across North America (Henry Hub), Europe (NBP and TTF), and Asia (Japanese LNG import prices).
- **Econometric tests.** Applies bivariate error-correction models with endogenous structural breaks to measure long-run equilibrium and asymmetric adjustment speeds.
- **Arbitrage bands.** Evaluates whether price convergence holds only when inter-regional spreads exceed liquefaction, freight, and regasification costs.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Regional market structure | Partially integrated, not one market | Physical bottlenecks preserve regional price gaps |
| Arbitrage adjustment | Asymmetric across hubs | Flexible LNG cargoes respond when spreads clear variable costs |
| U.S. hub linkage | Weakest direct integration | Domestic shale supply anchors Henry Hub |
| Structural breaks | Multiple regime shifts | Driven by shale growth, nuclear outages, and export buildout |

## Where the claims go beyond the evidence

- **Pre-2022 sample window:** The study ends before the 2022 European pipeline cut-off, which drove unprecedented TTF-to-Henry Hub spreads and reshaped global LNG trade flows.
- **Destination hub data gaps:** Our local data store tracks Henry Hub (`NG`) and crude oil (`CL`), not TTF or JKM futures. Direct trans-Atlantic gas-spread signals therefore require proxies.
- **Contract mix:** Equity returns of a U.S. exporter depend on its split between fixed-fee long-term contracts and spot-exposed marketing cargoes.

## Use in this repo

- **LNG arbitrage mechanics:** Explains why `LNG`'s merchant marketing upside spikes during regional gas dislocations while its core liquefaction margins stay anchored in `docs/tickers/LNG.md`.
- **Testable strategies:** Motivates testing U.S. gas storage tightness (`lng-ng-storage-cycle`) and oil-to-gas arbitrage proxies (`lng-oil-gas-spread-regime`) as signals for `LNG`.
