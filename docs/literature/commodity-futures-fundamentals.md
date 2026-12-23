# The Fundamentals of Commodity Futures Returns

**Citation.** Gary B. Gorton (Yale School of Management), Fumio Hayashi (Hitotsubashi University), and K. Geert Rouwenhorst (Yale School of Management). "The Fundamentals of Commodity Futures Returns". *Review of Finance* 17(1), January 2013, pp. 35–105. [doi.org/10.1093/rof/rfs019](https://doi.org/10.1093/rof/rfs019).

**Status.** **Used.** Motivates `pbr-eia-inventory-tightness`, `pbr-cot-crude-positioning`, and the physical-supply analysis in `docs/tickers/PBR.md`.

**Read.** Read on 2026-12-23 from the NBER working-paper abstract and RePEc summary. The publisher gates the final journal PDF, so individual commodity regression coefficients were not inspected verbatim.

## Summary

**Claim.** Commodity futures risk premia vary across commodities and over time with physical inventory levels through a non-linear convenience yield. Futures trader positioning does not predict excess returns.

**Method.**

- **Sample.** 31 commodity futures contracts matched with historical physical inventory series over multiple decades, plus CFTC Commitments of Traders positioning data.
- **Signals.** Normalized physical inventory levels, futures basis, prior spot and futures returns, spot price volatility, and trader net positions.
- **Evaluation.** Cross-sectional and time-series portfolio sorts and regressions testing Theory of Storage predictions against the Keynesian hedging-pressure hypothesis.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Physical inventories | Low inventories predict higher excess futures returns | Convenience yield falls non-linearly as stocks rise |
| Price-based proxies | Basis and prior returns track inventory state | Explains commodity momentum and carry premia |
| Trader positioning | No predictive power for futures risk premia | Rejects hedging pressure as a primary return driver |

## Where the claims go beyond the evidence

- **Futures vs. producer equities:** Commodity futures roll returns differ from oil-producer equity returns, which add corporate leverage, refining margins, currency moves, and sovereign risk.
- **Single-country inventory proxy:** U.S. EIA commercial crude stocks (`WPSR-CRUDE`) proxy global crude tightness well, yet OPEC spare capacity and Chinese stockpiling also move Brent and `PBR`.
- **Structural shale shift:** Rapid U.S. shale drilling after 2014 altered crude storage dynamics at Cushing relative to the pre-2013 sample.

## Use in this repo

- **Physical supply vs. positioning test:** Directly separates inventory fundamentals (`WPSR-CRUDE`) from futures speculator positioning (`COT-CL`) as candidate signals for `PBR`.
- **Testable strategies:** We test EIA crude inventory tightness in `pbr-eia-inventory-tightness` and test CFTC crude positioning in `pbr-cot-crude-positioning`.
