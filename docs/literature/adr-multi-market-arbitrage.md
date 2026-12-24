# Multi-Market Trading and Arbitrage

**Citation.** Louis Gagnon (Queen's University) and G. Andrew Karolyi (Cornell University). "Multi-market trading and arbitrage." *Journal of Financial Economics*, Vol. 97, No. 1, July 2010, pp. 53–80. DOI: `https://doi.org/10.1016/j.jfineco.2010.03.005`. No public code archive appears on the journal page.

**Status.** **used** — Quantifies price-parity deviations between US cross-listed ADRs and home-market ordinary shares and links them to currency shocks and arbitrage holding costs. It motivates `docs/tickers/SHEL.md` and `shel-gbp-adr-fx-regime`.

**Read.** Read on 2026-12-24 through published journal abstract and academic citation summaries. The sample count, mean parity deviation, and arbitrage-cost findings come from indexed summaries. Intraday microstructure tables and country sub-samples were not read verbatim.

## Summary

- **Claim.** US-listed American Depositary Receipts (ADRs) trade close to synchronous currency-adjusted home-market parity on average. Deviations widen sharply when holding costs, idiosyncratic volatility, and currency stress rise.
- **Method.** The authors match intraday US prices and quotes for 506 cross-listed stocks from 35 countries against synchronous, exchange-rate-adjusted prices in their home markets. They measure parity deviations in basis points and test how transaction costs, short-sale constraints, and FX volatility affect mean reversion.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Sample breadth | 506 US cross-listed stocks across 35 countries | Synchronous intraday ADR vs. home-market comparison |
| Mean parity deviation | Full sample, currency-adjusted | Economically small average deviation of 4.9 basis points |
| Extreme deviations | High volatility and high holding-cost regimes | Volatile, large parity swings driven by arbitrage holding costs and conversion frictions |
| Currency transmission | USD vs. home-currency exchange rate | FX moves enter ADR prices directly alongside home-market and US index returns |

## Where the claims go beyond the evidence

- **Intraday vs. daily bars.** The sharpest arbitrage deviations occur intraday during overlapping hours and decay within minutes, whereas our store tracks daily NYSE closes.
- **Developed vs. emerging liquidity.** Large UK ADRs like `SHEL` have deep London liquidity and fast JPMorgan depositary conversion, so average parity gaps are tighter than the 35-country mean.
- **Daily FX translation.** Even with tight parity, USD-denominated ADR returns embed GBP/USD translation effects and London-to-New-York overnight gaps.

## Use in this repo

- **Frames `SHEL`'s ADR mechanics.** `docs/tickers/SHEL.md` tracks `SHEL` as a USD-priced NYSE ADR representing two UK ordinary shares. Exchange-rate translation (`GBPUSD` / `DEXUSUK`) and London primary-market flows enter every daily bar.
- **Motivates FX-regime gating.** `shel-gbp-adr-fx-regime` tests whether gating `SHEL` on sterling exchange-rate momentum (`DEXUSUK`) and `SHEL` trend improves risk-adjusted returns after spreads and UK tax.
- **Applies across ADR tickers.** The same multi-market framework applies to `PBR` and other NYSE-listed foreign private issuers in the registry.
