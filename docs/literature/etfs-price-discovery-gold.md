# The Influence of ETFs on the Price Discovery of Gold, Silver and Oil

**Citation.** Stoyu I. Ivanov (San Jose State University). "The influence of ETFs on the price discovery of gold, silver and oil." *Journal of Economics and Finance* 37(3), 453–462, July 2013. [DOI 10.1007/s12197-011-9205-8](https://doi.org/10.1007/s12197-011-9205-8). No public code release. Intraday futures and ETF prices come from commercial tick feeds.

**Status.** **Used.** Supports using US-listed physical gold ETFs (`GLD` and `AAAU`) as primary daily price-discovery vehicles rather than futures contracts in `docs/tickers/AAAU.md` and `aaau-*` strategies.

**Read.** Read on 2026-12-30 through web-search summaries of the published *Journal of Economics and Finance* article and RePEc abstract. I did not obtain the full Springer PDF behind the paywall, so the table reports only methodology and qualitative price-discovery findings verified in published summaries.

## Summary

**Claim.** Liquid physically backed gold and silver ETFs shifted primary intraday price discovery away from futures markets into the ETF market. Crude oil did not show this shift and kept price discovery in futures.

**Method.**

- **Sample and frequency.** One-minute intraday price series from 1 March 2009 to 31 August 2009 across `GLD`, `SLV`, `USO`, and their matching COMEX and NYMEX futures contracts.
- **Metrics.** Tracking error, intraday pricing deviations between ETFs and underlying futures, and Hasbrouck Information Share models of price discovery.
- **Comparison.** Contrasts physically backed precious-metal trusts (`GLD`, `SLV`) with a futures-rolling energy fund (`USO`).

**Findings, as the source reports them.**

| Setting | Metric | Reported value |
| --- | --- | --- |
| `GLD` and `SLV` vs COMEX futures (Mar–Aug 2009) | Primary locus of intraday price discovery | Shifted from futures to ETFs |
| `USO` vs NYMEX crude futures (Mar–Aug 2009) | Primary locus of intraday price discovery | Remained in futures |
| `GLD`, `SLV`, `USO` (1-minute bars) | Tracking efficiency vs underlying | Tight tracking and small deviations |

## Where the claims go beyond the evidence

- **Short six-month crisis window.** March to August 2009 sits right after the 2008 financial crisis when retail gold ETF inflows surged. Price-discovery shares can shift back to COMEX futures during quiet or Asian-session periods.
- **US equity-hours bias.** One-minute ETF bars cover only US equity trading hours, whereas COMEX gold futures trade nearly 24 hours a day. The study cannot measure overnight price discovery.
- **Single-ETF focus.** The paper studies `GLD` alone among gold funds. Lower-fee, lower-volume physical gold trusts such as `AAAU` (launched in 2018) inherit `GLD`'s arbitrage link but carry wider quoted spreads (3 bps versus 1 bp).

## Use in this repo

- **Validates ETF execution over futures for gold strategies.** Physical gold trusts hold allocated bullion with no futures roll or contango. Daily strategies on `GLD` and `AAAU` therefore avoid the roll drag in `docs/literature/commodity-futures-facts.md`.
- **Explains the fee-versus-spread trade-off between `AAAU` and `GLD`.** `AAAU` charges 0.18% a year against `GLD`'s 0.40%, saving 22 bps per year for buy-and-hold or slow-rebalance portfolios. However, `AAAU`'s wider 3 bps spread against `GLD`'s 1 bp spread penalizes high-turnover trading.
- **Motivates testing turnover-sensitive vs slow-rebalance `AAAU` rules.** Our `AAAU` suite compares slow monthly allocations against high-turnover mean reversion. That comparison measures where the 22 bps fee advantage beats the 2 bps extra spread.
