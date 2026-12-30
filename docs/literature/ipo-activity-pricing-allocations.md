# A Review of IPO Activity, Pricing, and Allocations

**Citation.** Jay R. Ritter (University of Florida) and Ivo Welch (Yale School of Management). "A Review of IPO Activity, Pricing, and Allocations." *The Journal of Finance*, Vol. 57, No. 4 (August 2002), pp. 1795–1828. DOI: <https://doi.org/10.1111/1540-6261.00478>. Empirical dataset compiled from Thomson Financial Securities Data, CRSP, and Ritter's IPO database.

**Status.** **used** — `docs/tickers/PLTR.md` uses its analysis of IPO allocation conflicts, non-stationarity, and post-listing performance to frame Palantir's 2020 NYSE direct listing and post-listing volatility.

**Read.** Read on 2026-12-30 from published bibliographic records and academic summaries of the *Journal of Finance* review. I did not read the full PDF tables verbatim, so the table reports only verified headline numbers from the 1980–2001 sample.

**Summary.**

- **Claim**: Traditional asymmetric-information models cannot fully explain IPO waves, severe first-day underpricing, or long-run return dispersion. Share-allocation agency conflicts and investor sentiment play a central role, and IPO patterns are non-stationary across market cycles.
- **Method**: Literature review and empirical update covering 6,249 U.S. IPOs from 1980 to 2001. The authors measure first-day returns from offer price to first close and three-year buy-and-hold returns from first close relative to the CRSP value-weighted market index.
- **Findings, as the source reports them**:

| Metric | Sample (1980–2001) | Reported figure |
| --- | --- | ---: |
| U.S. IPO count | 1980–2001 | 6,249 IPOs |
| Average first-day return | Offer price to first close | +18.8% |
| Three-year market-adjusted return | First close to year 3 vs. CRSP VW | -23.4% |

**Where the claims go beyond the evidence.**

- **Dot-com bubble dominance.** The 1999–2000 technology boom heavily pulls the 22-year averages for both first-day underpricing and subsequent three-year underperformance.
- **No direct-listing sample.** The 1980–2001 data predate modern direct listings such as Spotify (2018) and Palantir (2020). The review motivates bypassing underwriters rather than testing direct-listing returns directly.
- **Benchmark sensitivity.** The authors themselves emphasize that three-year abnormal returns shrink sharply when benchmarked against size- and book-to-market-matched portfolios instead of the broad CRSP market index.

**Use in this repo.**

- **Why Palantir chose a direct listing.** `docs/tickers/PLTR.md` cites Ritter and Welch's review of underwriting fees and share-allocation conflicts. Those conflicts explain Palantir's September 2020 NYSE direct listing without primary issuance or lockups.
- **Non-stationary post-listing trajectories.** Palantir fell 84.62% from its January 2021 high to December 2022 before rallying more than 30-fold by late 2026. That path illustrates Ritter and Welch's warning that post-listing equity returns are non-stationary. It motivates volatility-managed and cross-asset sizing in the `pltr-*` strategies.
- **Related repo literature.** Connects to [Investor Sentiment and the Cross-Section of Stock Returns](baker-wurgler-investor-sentiment.md) and [Attention-Induced Trading and Returns: Evidence from Robinhood Users](robinhood-attention-trading.md).
