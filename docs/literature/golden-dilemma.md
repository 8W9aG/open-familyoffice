# The Golden Dilemma

**Citation.** Claude B. Erb (TCW Group) and Campbell R. Harvey (Duke University and NBER). "The Golden Dilemma." *Financial Analysts Journal* 69(4), 10–42, July/August 2013 (NBER Working Paper 18706, January 2013). [DOI 10.2469/faj.v69.n4.1](https://doi.org/10.2469/faj.v69.n4.1) and [NBER WP 18706](https://www.nber.org/papers/w18706). No public code release. The data come from public macro series, gold price histories, and TIPS yields.

**Status.** **Used.** The `gold-real-yield` strategy family, `docs/tickers/GLD.md`, and `docs/tickers/AAAU.md` rely on the real-rate opportunity-cost channel and real-price mean-reversion tests from this paper.

**Read.** Read on 2026-12-30 through web-search summaries of the published *Financial Analysts Journal* article and NBER Working Paper 18706. I did not obtain the full publisher PDF behind the Taylor & Francis paywall, so the table reports only headline figures verified across multiple published summaries.

## Summary

**Claim.** Gold holds its real purchasing power only over centuries, not over normal investment horizons of five to twenty years. Its real price moves strongly against real interest rates and reverts toward its historical mean over multi-year spans.

**Method.**

- **Sample and data.** Post-Bretton Woods US gold prices and US Consumer Price Index (CPI) data from 1975 through 2012. The sample also includes 10-year TIPS real yields from 1997 and multi-century series from Jastram.
- **Valuation metric.** The real price of gold, measured as the nominal dollar price divided by the US CPI, compared across decades and against real yields.
- **Empirical tests.** Correlations between real gold prices and 10-year TIPS yields, and regressions of future 10-year real gold returns on current real gold prices. The authors also compare gold volatility against CPI volatility.

**Findings, as the source reports them.**

| Setting | Metric | Reported value |
| --- | --- | --- |
| Post-1997 TIPS sample | Correlation of real gold price and 10-year TIPS yield | -0.82 |
| 1975 to 2012 | Short- to medium-term CPI hedge | Unreliable, high real volatility |
| Multi-century history | Long-run real purchasing power ("golden constant") | Roughly flat over centuries |
| 1975 to 2012 | High real gold price versus future real returns | Negative relation (mean reversion) |

## Where the claims go beyond the evidence

- **Post-2012 regime shift.** The sample ends in 2012 before a decade of negative European and Japanese yields, massive ETF growth, and central-bank reserve buying in 2022–2025. Those structural flows broke the tight 1997–2012 TIPS level correlation in 2023–2025.
- **Few independent 10-year observations.** A 1975–2012 window contains fewer than four non-overlapping 10-year periods. Mean-reversion regressions over overlapping multi-year horizons have low statistical power.
- **No trading-cost or tax model.** The analysis studies spot gold levels before ETF fees, bid-ask spreads, or the 28% US collectibles tax rate on grantor-trust gold ETFs.

## Use in this repo

- **Real-yield timing already works best on shocks, not levels.** In this repo, `gold-real-yield-shock-exit` (`papers/gold-real-yield-shock-exit/README.md`) exits `GLD` when 10-year TIPS yields jump by more than 0.50 percentage points in 20 days. That shock rule beat passive `GLD` on Sharpe (+0.58 versus +0.49), while slower level and 12-month real-yield rules (`gold-real-yield`, `gold-real-yield-12m`) failed.
- **Real-price mean reversion failed in backtests.** The repo's `gold-real-value`, `gold-real-value-zscore`, and `gold-real-value-dear` strategies all failed because gold stayed expensive relative to CPI for years at a time.
- **Application to `AAAU`.** `AAAU` gives the same physical gold exposure as `GLD` at a 0.18% sponsor fee instead of 0.40%. Any strategy that tests real-yield, dollar, or trend timing on `AAAU` faces the same macro drivers and the same risk of sitting out long rallies.
