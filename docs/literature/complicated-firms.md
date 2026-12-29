# Complicated Firms

**Citation.** Lauren Cohen (Harvard Business School and NBER) and Dong Lou (London School of Economics), "Complicated Firms," *Journal of Financial Economics*, Vol. 104, Issue 2, May 2012, pp. 383–400, DOI `10.1016/j.jfineco.2011.08.006`. Abstract and publisher record: <https://doi.org/10.1016/j.jfineco.2011.08.006>.

**Status.** **used**: motivates lead-lag cross-predictability strategies that trade multi-segment conglomerates like `TXT` from lagged pure-play sector and defense-peer signals.

**Read.** Read on 2026-12-29 from the published abstract, working-paper summary records, and bibliographic metadata. We did not inspect the full PDF tables or online appendix verbatim. Published summaries provide the headline figures below, marked as secondary where we did not verify them against original tables.

## Summary

- **Claim**: Information processing constraints delay price updates in multi-segment conglomerates relative to pure-play firms. Returns of single-segment peer portfolios predict conglomerate returns in the following month.
- **Method**: The authors use CRSP and Compustat Segments data from 1976 to 2009. For each multi-segment U.S. conglomerate, they build a sales- or asset-weighted "pseudo-conglomerate" of standalone firms in the same two-digit SIC industries. Each month, they sort conglomerates into deciles by their pseudo-conglomerate's lagged one-month return. They evaluate calendar-time long-short portfolio returns (1977–2009) against Fama-French, Carhart momentum, and liquidity factors. They also test whether analyst forecast revisions on standalone firms predict revisions on complicated peers.
- **Findings, as the source reports them**:

| Metric | Setting | Reported value |
| :--- | :--- | ---: |
| Equal-weighted long-short monthly return | Decile 10 minus Decile 1, 1977–2009 (secondary) | ~117–118 bps/month |
| Value-weighted long-short monthly alpha | Factor-adjusted decile spread, 1977–2009 (secondary) | ~87–89 bps/month |
| Complexity monotonicity | More segments increase return lag | Positive and significant |
| Analyst revision lag | Standalone revisions predicting conglomerate revisions | Positive and significant |

## Where the claims go beyond the evidence

- **Pre-algorithmic sample period**: The 1976–2009 sample ends before modern ETF sector trading, automated segment-mapping feeds, and widespread factor arbitrage. The paper does not test post-2010 decay.
- **Gross returns before turnover costs**: Monthly decile rebalancing across mid-cap conglomerates incurs bid-ask spread and short-borrowing costs that can erode much of the value-weighted spread.
- **Annual Compustat segment weights**: Segment sales weights update once a year and can lag divestitures or acquisitions, introducing noise into the pseudo-conglomerate benchmark.
- **Cross-sectional decile construction**: Sorting hundreds of conglomerates differs from trading a single multi-segment stock (`TXT`) in time series against its pure-play peers.

## Use in this repo

- **Direct test on `TXT`**: Textron (`TXT`) spans civil aviation, military rotorcraft, defense systems, and industrial vehicles. Pure-play defense ETFs (`PPA`), industrial leaders (`CAT`), and defense primes (`LMT`, `RTX`) approximate a live pseudo-conglomerate signal.
- **Complementary to existing diffusion reviews**: Links directly to [industry-information-diffusion.md](industry-information-diffusion.md) and [upstream-downstream-cross-predictability.md](upstream-downstream-cross-predictability.md), extending customer-supplier lags to multi-segment complexity lags.
- **Corporate-structure caveat**: Textron's November 2026 agreement to divest its Industrial segment shrinks its segment count and reduces future complexity lag if the deal closes.
