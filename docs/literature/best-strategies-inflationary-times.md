# The Best Strategies for Inflationary Times

**Citation.** Henry Neville (Man Group), Teun Draaisma (Man Group), Ben Funnell (Man Group), Campbell R. Harvey (Duke University and Man Group), and Otto Van Hemert (Man Group). "The Best Strategies for Inflationary Times." *The Journal of Portfolio Management* 47(8), pages 8–37, published 9 July 2021, DOI `10.3905/jpm.2021.1.274`. Working paper on SSRN (`10.2139/ssrn.3813202`). Crossref lists no retraction or correction.

**Status.** **used**. The `commodities-in-inflation` strategy family (`#2704`) and `AU` gold-equity macro strategies draw directly on its inflation-regime findings.

**Read.** Read on 27 December 2026 from Crossref metadata and published summaries of the Man Group / *Journal of Portfolio Management* paper. SSRN blocked automated downloads (HTTP 403) and a journal paywall blocks the PDF. Headline real-return averages and regime counts come from published summaries. Exact sub-sector tables and per-episode dates remain unverified from the full PDF.

## Summary

**Claim.** Both passive equities and government bonds deliver negative real returns during high-inflation surges, whereas broad commodities, gold, and multi-asset trend-following deliver strong positive real returns.

**Method.** The authors examine nearly a century of monthly data from 1926 to 2020 across the United States, the United Kingdom, and Japan. They identify 34 inflationary regimes across the three countries, including 8 major U.S. inflationary episodes where year-on-year CPI inflation reaches 5% or higher. They compute annualized real returns for passive assets (stocks, bonds, commodities, gold, collectibles) and active strategies (trend-following, equity factors). They compare those returns during inflationary regimes against non-inflationary periods.

**Findings, as the source reports them.**

| Asset or strategy | Setting | Reported annualized real return |
| --- | --- | --- |
| Broad commodities | 8 U.S. inflationary regimes (CPI >= 5%), 1926–2020 | Approximately +14% per year (positive in all 8 U.S. regimes) |
| Long-term U.S. Treasuries | 8 U.S. inflationary regimes, 1926–2020 | Approximately -8% per year |
| Passive U.S. equities | 8 U.S. inflationary regimes, 1926–2020 | Approximately -7% per year |
| Corporate bonds (IG and HY) | 8 U.S. inflationary regimes, 1926–2020 | Approximately -7% per year |
| Gold | 8 U.S. inflationary regimes, 1926–2020 | Strong positive real return during inflation surges, weak outside them |
| Multi-asset trend-following | 8 U.S. inflationary regimes, 1926–2020 | Strongest active strategy across inflationary episodes |

## Where the claims go beyond the evidence

- **Regime endpoints use hindsight.** Identifying the peak of a CPI wave requires knowing that inflation subsequently fell. A live strategy cannot observe the regime end in real time, which explains why live CPI-gated exits struggle around peaks.
- **Small number of U.S. episodes.** Eight U.S. regimes over 95 years provide limited independent degrees of freedom. Bretton Woods also fixed gold prices before 1971.
- **Paywalled tables limit precision.** Exact gold-spot versus gold-futures real returns and mining-sector equity returns could not be verified from the paywalled PDF.
- **No trading-cost or carry breakdown in the summary.** Commodity futures roll yields and equity transaction costs vary widely across decades and materially affect net returns.

## Use in this repo

- **Explains the exit problem in `commodities-in-inflation`.** Issue `#2704` notes that three trials in `commodities-in-inflation` failed to find a CPI exit that is neither late in 2008 nor noisy after 2020. Because the paper's regime peak is hindsight-defined, price-based trend or breakeven-inflation (`T10YIE`) / real-yield (`DFII10`) rules are better suited for live exits than realized CPI peaks.
- **Motivates trend-following over static inflation holding for `AU`.** Gold earns most of its real return during inflation and real-rate shocks and stagnates outside them. Combining `AU` with trend filters or cross-asset rotation against `TLT`, `SPY`, and `GLD` tests whether active trend captures inflation upswings without sitting through multi-year bear markets.
- **No protocol change needed.** This review closes `#2704` and informs `docs/tickers/AU.md` and commodity-equity strategy design.
