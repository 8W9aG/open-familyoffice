# Is Public Expenditure Productive

**Citation.** David Alan Aschauer (Federal Reserve Bank of Chicago). "Is Public Expenditure Productive?" *Journal of Monetary Economics*, Vol. 23, No. 2, pp. 177–200, March 1989. DOI: [10.1016/0304-3932(89)90047-0](https://doi.org/10.1016/0304-3932(89)90047-0).

**Status.** **used** — motivates infrastructure-cycle and commodity-link strategies (`pwr-copper-electrification-regime`, `pwr-vix-infrastructure-vol-target`) and the macro analysis in `docs/tickers/PWR.md`.

**Read.** Read bibliographic metadata, empirical setup, and core elasticity findings via web search summaries on 2026-12-24. We did not inspect the full PDF or econometric tables verbatim.

## Summary

- **Claim:** Core physical public infrastructure—including power, transport, and water networks—strongly raises private-sector productivity, whereas non-core military spending does not.
- **Method:** The author estimates U.S. private-sector production functions using annual data from 1949 to 1985. He regresses output and productivity on private capital, labor, and disaggregated public capital stocks.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Sample period | Annual U.S. macroeconomic time series | 1949–1985 |
| Output elasticity of public capital | Aggregate private production function | ~0.39 |
| Core vs. military capital | Disaggregated public investment | Core infrastructure drives productivity |

## Where the claims go beyond the evidence

- **Time-series unit-root and reverse-causality risk.** Subsequent econometric critiques showed that aggregate 1949–1985 level regressions can overstate elasticity when output growth funds public capital.
- **Aggregate macro scope.** National production-function elasticities do not directly translate into timing signals for individual engineering stocks.
- **Financing and crowd-out omitted.** The baseline specification omits tax distortions and interest-rate effects of debt-financed infrastructure programs.

## Use in this repo

- **Anchors the electrification and grid-modernization thesis.** Power-grid transmission and data-center substations represent modern core infrastructure that unlocks private AI and industrial productivity, directly driving `PWR`'s multi-year demand.
- **Motivates copper and macro-regime filters.** Strategies `pwr-copper-electrification-regime` and `pwr-vix-infrastructure-vol-target` test whether physical electrification inputs (`FCX`) and market-stress gates (`VIXCLS`) improve `PWR` risk-adjusted returns.
- **Pairs with geopolitical and macro reviews.** This review complements [Measuring Geopolitical Risk](measuring-geopolitical-risk.md).
