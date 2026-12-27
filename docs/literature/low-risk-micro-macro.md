# The Low-Risk Anomaly: A Decomposition into Micro and Macro Effects

**Citation.** Malcolm Baker (Harvard Business School and NBER), Brendan Bradley (Acadian Asset Management), and Ryan Taliaferro (Acadian Asset Management). "The Low-Risk Anomaly: A Decomposition into Micro and Macro Effects." *Financial Analysts Journal*, Vol. 70, No. 2 (March/April 2014), pp. 43–58. DOI: <https://doi.org/10.2469/faj.v70.n2.2>. Two authors work at Acadian Asset Management, an institutional manager of managed-volatility equity portfolios.

**Status.** **used** — `docs/tickers/SPHD.md` and the `sphd-*` strategy family use this decomposition to evaluate how sector caps and defensive sector tilts affect low-volatility high-dividend ETFs.

**Read.** Read via web search summaries of the *Financial Analysts Journal* abstract and Harvard Business School / CFA Institute summaries on 2026-12-28. The full PDF, tables, and figures were not read verbatim.

**Summary.**

- **Claim:** The low-risk anomaly has two distinct sources. A micro leg selects low-beta stocks within industries or countries. A macro leg allocates to low-beta industries or countries. Both legs contribute materially to risk-adjusted outperformance.
- **Method:** Decomposes low-beta equity portfolios into micro (within-industry or within-country) and macro (across-industry or across-country) exposures. Tests U.S. equities (1968–2012) and up to 31 developed global markets (1989–2012).
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| U.S. equity sample (1968–2012) | Low-risk portfolios earn competitive or higher absolute returns with lower risk than high-risk portfolios. |
| Global developed markets (1989–2012, up to 31 countries) | Both micro (stock selection) and macro (country and industry selection) contribute significantly to the low-risk anomaly. |
| Portfolio construction implication | Relaxing strict sector and country benchmark constraints captures more of the macro low-risk effect than sector-neutral portfolios. |

*Note: We did not read the exact decomposed CAPM alpha figures for the micro and macro legs verbatim, so we omit them.*

**Where the claims go beyond the evidence.**

- **Practitioner conflict of interest.** Two of the three authors manage low-volatility equity mandates at Acadian Asset Management, which benefits from institutional adoption of managed-volatility products.
- **Historical rate-regime tailwind.** Both sample windows (1968–2012 and 1989–2012) overlap a three-decade secular decline in U.S. Treasury yields after 1981, which boosted bond-proxy defensive sectors such as utilities and consumer staples.
- **No implementation costs or taxes.** The decomposition abstracts from turnover, sector-rebalancing transaction costs, and dividend tax drag on defensive sectors.

**Use in this repo.**

- **Direct link to `SPHD` index rules.** The S&P 500 Low Volatility High Dividend Index caps each GICS sector at 10 stocks in its 75-stock screen and 25% of index weight. Baker, Bradley, and Taliaferro show sector tilts drive part of the low-risk effect. `SPHD` thus keeps a strong tilt toward financials, staples, and utilities while capping extreme concentration.
- **Rate-sensitivity hypothesis.** Because the macro leg relies heavily on rate-sensitive defensive sectors, our `sphd-*` strategies explicitly test rate-regime filtering (`DGS10` / `TLT`) and defensive-versus-growth duels (`SPY`, `SCHD`, `VIG`) across the post-2022 higher-rate regime.
- **Complements existing review.** This review extends `docs/literature/benchmarks-limits-to-arbitrage-low-vol.md` (Baker, Bradley, and Wurgler 2011) from institutional limits to arbitrage into sector-versus-stock decomposition.
