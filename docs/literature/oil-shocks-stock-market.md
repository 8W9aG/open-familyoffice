# The Impact of Oil Price Shocks on the U.S. Stock Market

**Citation.** Lutz Kilian (University of Michigan and CEPR) and Cheolbeom Park (Korea University). "The Impact of Oil Price Shocks on the U.S. Stock Market". *International Economic Review* 50(4), November 2009, pp. 1267–1287. [doi.org/10.1111/j.1468-2354.2009.00568.x](https://doi.org/10.1111/j.1468-2354.2009.00568.x).

**Status.** **Used.** Motivates decomposing oil price moves into demand and supply regimes in `docs/tickers/XOM.md`, `xom-oil-demand-shock-regime`, and `xom-integrated-energy-rotation`. Closes #3827.

**Read.** Read on 2026-12-24 from the published abstract, CEPR Discussion Paper summary, and variance-decomposition overview. The publisher gates the full journal PDF, so individual industry impulse-response tables were not inspected verbatim.

## Summary

**Claim.** The response of U.S. real stock returns to an oil price shock depends on the structural source of the shock. Demand shocks drive far more stock-return variation than crude supply shocks.

**Method.**

- **Structural VAR.** Estimates a four-variable monthly structural vector autoregression over February 1973 to December 2006.
- **Shock identification.** Separates oil price moves into crude supply shocks, global aggregate demand shocks, and oil-market-specific precautionary demand shocks.
- **Equity metrics.** Measures cumulative impulse responses and forecast-error variance decompositions for aggregate U.S. real stock returns and industry portfolios.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Sample period | Feb 1973 to Dec 2006 | Monthly U.S. real stock returns |
| Total oil-market variance share | About 22% | Long-run forecast-error variance of U.S. stock returns |
| Crude oil supply shocks | Minor impact | Small share of long-run equity variance |
| Global aggregate demand shocks | Positive equity co-movement | Oil and stocks rise together on global expansion |
| Oil-specific demand shocks | Negative equity impact | Precautionary supply fears depress aggregate stocks |

## Where the claims go beyond the evidence

- **Recursive identification assumptions:** The structural VAR imposes zero contemporaneous response of global oil production to demand shocks within a month. High-frequency financial markets can violate recursive orderings.
- **Pre-shale sample:** The 1973–2006 sample predates U.S. shale oil production. Shale later made the United States a net petroleum exporter and changed how oil shocks hit the domestic economy.
- **Unobservable real-time shocks:** A full-sample structural VAR uses future data to estimate orthogonal shocks. Live trading rules must rely on causal market proxies such as joint oil and equity momentum.

## Use in this repo

- **Causal demand-shock proxy:** Motivates `xom-oil-demand-shock-regime`, which holds `XOM` when trailing 63-day `DCOILWTICO` and `SPY` returns are both positive. Joint oil and equity strength proxies a global demand expansion rather than a stagflationary supply shock.
- **Energy sector rotation:** Explains why integrated energy equities (`XOM`, `CVX`, `COP`) behave differently from the broad market across oil regimes in `docs/tickers/XOM.md` and `xom-integrated-energy-rotation`.
