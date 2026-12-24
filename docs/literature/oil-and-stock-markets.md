# Oil and the Stock Markets

**Citation.** Charles M. Jones (Princeton University) and Gautam Kaul (University of Michigan). "Oil and the Stock Markets". *The Journal of Finance* 51(2), June 1996, pp. 463–491. [doi.org/10.1111/j.1540-6261.1996.tb02691.x](https://doi.org/10.1111/j.1540-6261.1996.tb02691.x).

**Status.** **Used.** Establishes the cash-flow transmission benchmark between oil prices and U.S. equities in `docs/tickers/XOM.md`, `xom-oil-equity-lead-lag`, and `xom-inflation-rate-regime`.

**Read.** Read on 2026-12-24 from the published abstract and empirical overview. The publisher gates the full journal PDF, so quarterly regression coefficients across the four countries were not inspected verbatim.

## Summary

**Claim.** Postwar oil price shocks significantly reduce aggregate stock returns across major economies. In the United States and Canada, rational changes in current and future real cash flows fully explain the equity reaction.

**Method.**

- **Cash-flow valuation model.** Tests a present-value framework that separates oil-shock effects on expected real cash flows from changes in expected returns.
- **Multi-country sample.** Evaluates quarterly postwar stock returns, industrial production, and producer price oil indices for the United States, Canada, the United Kingdom, and Japan.
- **Rationality test.** Checks whether oil shocks retain predictive power for stock returns after controlling for realized future cash flows.

**Findings, as the source reports them.**

| Market | Cash-flow channel | Overreaction beyond cash flows |
| --- | --- | --- |
| United States | Explains stock reaction | None detected |
| Canada | Explains stock reaction | None detected |
| United Kingdom | Partial explanation | Oil shocks cause larger moves than cash flows justify |
| Japan | Partial explanation | Oil shocks cause larger moves than cash flows justify |

## Where the claims go beyond the evidence

- **Aggregate index focus:** Aggregate equity indices blend oil consumers with oil producers. Opposite cash-flow exposures cancel out at the index level and hide producer-specific dynamics.
- **Symmetric oil specification:** The study treats oil price rises and drops symmetrically without separating demand booms from supply disruptions.
- **Quarterly horizon:** Quarterly regressions miss shorter trading-horizon lead-lag effects documented in daily and monthly studies.

## Use in this repo

- **Producer cash-flow sign flip:** For an integrated producer like `XOM`, higher crude prices lift upstream cash flows while pressuring broad inflation and bonds (`AGG` beta −0.36). This motivates `xom-inflation-rate-regime` and `xom-oil-equity-lead-lag`.
- **Benchmark for efficiency:** Sets the null hypothesis that U.S. equity markets price oil cash-flow shocks quickly. Any simple oil-momentum rule on `XOM` therefore tests market efficiency cleanly.
