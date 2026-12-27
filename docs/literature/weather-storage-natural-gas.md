# Weather, storage, and natural gas price dynamics

**Citation.** Xiaoyi Mu (University of Dundee). "Weather, storage, and natural gas price dynamics: Fundamentals and volatility". *Energy Economics* 29(1), January 2007, pp. 46–63. DOI: [10.1016/j.eneco.2006.04.003](https://doi.org/10.1016/j.eneco.2006.04.003).

**Status.** **used** — closes `#2926`, informs natural gas storage and weather-shock analysis in `docs/tickers/KMI.md` and `docs/tickers/NGS-STORAGE.md`, and guides how this repo evaluates `NG` and midstream pipeline strategies.

**Read.** Read on 2026-12-27 from the published abstract, RePEc entry, and academic search summaries. The publisher gates the full journal PDF, so exact GARCH parameter tables and appendix checks remain unread. Every finding below comes from the published abstract and secondary summaries and carries that caveat.

## Summary

- **Claim.** Weather shocks and weekly storage announcements drive both the conditional mean and the conditional volatility of U.S. natural gas futures returns.
- **Method.** The author estimates a GARCH model on daily NYMEX natural gas futures returns from January 1997 through December 2000. The model pairs heating-degree-day weather surprises (temperature deviations from seasonal normals) with weekly natural gas storage release indicators and day-of-week dummies across contract maturities.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Weather-shock impact | Daily NYMEX gas futures, 1997–2000 | Weather surprises move both conditional mean returns and conditional volatility | Published abstract |
| Storage-report day volatility | Weekly storage announcement days | Return volatility jumps substantially on official storage release days | Published abstract |
| Monday volatility effect | Day-of-week variance dummies | Volatility is considerably higher on Mondays as weekend weather updates arrive | Published abstract |
| Volatility persistence | GARCH variance equation | Adding weather and storage fundamentals reduces residual volatility persistence | Secondary summary |
| Samuelson maturity effect | Futures curve across maturities | Futures price volatility declines as contract maturity horizon lengthens | Published abstract |

## Where the claims go beyond the evidence

- **Pre-shale four-year sample.** The 1997–2000 sample ends before the U.S. shale gas boom, before the 2002 EIA takeover of weekly storage reporting, and before U.S. LNG exports began in 2016.
- **Storage surprise construction.** Without the full PDF, exact surprise definitions (survey consensus versus seasonal five-year average versus model residual) remain unverified. Point-in-time consensus forecasts are also absent from free archives.
- **No trading-cost or out-of-sample test.** The paper models conditional return variance in sample rather than testing a tradable strategy after futures roll costs and slippage.
- **Unverified table precision.** Exact GARCH coefficients, t-statistics, and post-report drift windows require inspecting the gated PDF.

## Use in this repo

- **Point-in-time limit on `macro-calendar` `ngs.storage`.** Our `macro-calendar` store keeps EIA's latest revised storage values rather than first-release vintages. It also lacks historical analyst consensus forecasts. A backtest can compute a rough deviation against a trailing five-year mean. That proxy still carries revision look-ahead unless a live tick records first-release vintages.
- **Volatility versus mean on `NG` and `KMI`.** Mu (2007) shows that storage days and winter weather shocks spike `NG` volatility sharply. That explains why `natgas-storage-deficit-hourly` failed net-of-cost hurdles. It also explains why pipeline operators like `KMI` capture windfall storm quarters (such as Q1 2026 Winter Storm Fern) without matching `NG`'s daily volatility.
- **Closes `#2926`.** Resolves the open literature issue referenced by `docs/literature/noaa.md` and `docs/tickers/NGS-STORAGE.md`.
