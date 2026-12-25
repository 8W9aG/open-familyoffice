# Do Industries Lead Stock Markets?

**Citation.** Harrison Hong (Princeton University), Walter Torous (UCLA), and Rossen Valkanov (UCSD), *"Do Industries Lead Stock Markets?"*, *Journal of Financial Economics*, Vol. 83, No. 2 (February 2007), pp. 367–396. DOI: `10.1016/j.jfineco.2005.09.010`.

**Status.** **used**: motivates the cross-sector lead-lag and relative-momentum tests in `docs/tickers/VHT.md`, `vht-spy-defensive-market-switch`, and `vht-qqq-healthcare-tech-barbell`.

**Read.** Read on 2026-12-26 via the *Journal of Financial Economics* abstract and published summary records. Full international regression tables and robustness appendices were not inspected verbatim.

## Summary

- **Claim:** Returns of economically sensitive industries lead aggregate stock market returns by up to two months because fundamental information diffuses gradually across specialized investor groups.
- **Method:** The authors regress aggregate US market returns on lagged returns of 34 industry portfolios. They repeat the test across the eight largest non-US equity markets. They then compare each industry's market-forecasting power against its ability to forecast macroeconomic activity such as industrial production growth.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| Lead-lag horizon | 34 US industry portfolios | Select industries forecast broad market returns up to 2 months ahead |
| Direction of predictability | Industry versus broad index | Industries lead the aggregate market more than the market leads industries |
| International check | Eight largest non-US equity markets | Similar industry lead-lag patterns appear abroad |
| Macro link | Industrial production forecasts | Predictive industries also forecast macroeconomic fundamentals |

## Where the claims go beyond the evidence

- **Sample sensitivity:** Later replications show that industry-to-market lead-lag predictability weakens across extended samples and alternative industry definitions.
- **Cyclical versus defensive split:** Cyclical industries like retail, metals, and petroleum drive most of the lead-lag signal, whereas defensive healthcare carries weaker macro-leading power.
- **Pre-algorithmic liquidity:** The sample precedes modern ETF arbitrage and high-frequency cross-asset execution that speed up information diffusion.

## Use in this repo

- **Motivates sector-to-market switching:** `vht-spy-defensive-market-switch` and `vht-qqq-healthcare-tech-barbell` test whether monthly relative momentum between `VHT` and broad indexes (`SPY`, `QQQ`) captures slow information diffusion net of costs and taxes.
- **Separates defensive healthcare from cyclical leaders:** Healthcare is less sensitive to industrial production than cyclical sectors. Therefore, `VHT` acts as a defensive refuge when cyclical momentum rolls over (`docs/tickers/VHT.md`).
- **Testable refutation:** Out-of-sample tests after 2013 check whether post-ETF arbitrage removed any monthly sector-switching advantage.
