# Reaching for Dividends

**Citation.** Hao Jiang (Michigan State University) and Zheng Sun (University of California, Irvine). "Reaching for Dividends." *Journal of Monetary Economics*, 115, 321–338, October 2020. DOI: `10.1016/j.jmoneco.2019.08.003`. Working paper circulated as "Equity Duration: A Puzzle on High Dividend Stocks."

**Status.** **used** — motivates `docs/tickers/VZ.md` and `VZ` rate-regime strategies by explaining why high-dividend equities exhibit longer empirical duration than textbook models predict.

**Read.** Read via journal abstract and academic summaries on 2026-12-27. We did not read the full PDF or inspect all regression tables verbatim, so this page reports only verified metadata and headline qualitative results.

## Summary

- **Claim.** Standard dividend-discount models predict that high-dividend stocks carry shorter equity duration because investors receive cash sooner. Empirically, high-dividend stocks exhibit longer duration and stronger negative sensitivity to interest-rate increases because falling yields push income-seeking investors into dividend funds.
- **Method.** The authors combine CRSP stock returns, Compustat fundamentals, CRSP mutual fund flows, Thomson Reuters mutual fund holdings, and 13F institutional filings. They measure equity duration across dividend-yield portfolios and test how interest-rate changes shift flows into income-oriented equity funds. They then trace how those flows move prices and future excess returns of high-dividend stocks.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Empirical equity duration | High-dividend stocks show longer rate duration than low-dividend stocks |
| Rate-driven fund flows | Falling interest rates trigger statistically significant inflows into income-oriented equity funds |
| Institutional demand | Income funds and insurers overweight high-dividend equities when fixed-income yields fall |
| Valuation and future returns | Rate-driven inflows raise high-dividend valuations and lower subsequent excess returns |

## Where the claims go beyond the evidence

- **Post-2008 low-rate regime weight.** Zero-rate monetary policy after 2008 amplified yield-seeking behavior. Sensitivity can differ during sustained high-inflation tightening cycles.
- **Sector confounding.** High-dividend portfolios cluster in utilities, telecoms, and staples that also carry heavy debt loads. Separating flow pressure from balance-sheet refinancing costs remains difficult.
- **No trading-cost backtest.** The paper documents cross-sectional duration and flow effects rather than a live, cost-adjusted timing rule on a single ticker.

## Use in this repo

- **Explains `VZ`'s bond-proxy behavior.** Verizon pairs a high dividend yield with heavy corporate debt. Yield-seeking clienteles treat `VZ` as a bond substitute, which amplifies losses when Treasury yields rise.
- **Connects to existing literature.** Complements `docs/literature/bond-like-stocks.md`, `docs/literature/implied-equity-duration.md`, and `docs/literature/dividend-disconnect.md`.
- **Motivates rate-regime strategies.** Switching between `VZ` and cash, Treasury bonds (`TLT`, `IEF`), or less rate-sensitive equities when `fred.DGS10` rises directly tests whether this duration mechanism is tradable.
