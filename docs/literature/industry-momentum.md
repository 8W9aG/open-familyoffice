# Do Industries Explain Momentum?

**Citation.** Tobias J. Moskowitz (University of Chicago) and Mark Grinblatt (UCLA). "Do Industries Explain Momentum?". *Journal of Finance* 54(4), August 1999, pp. 1249–1290. [doi.org/10.1111/0022-1082.00146](https://doi.org/10.1111/0022-1082.00146).

**Status.** **Used.** Backs `amd-smh-industry-momentum` and `amd-semi-tech-leaders-rotation`, which condition `AMD` exposure on semiconductor sector momentum.

**Read.** Read on 2026-12-23 from the published abstract and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period factor tables were not inspected verbatim.

## Summary

**Claim.** Industry momentum accounts for a large share of individual stock momentum profits. Buying past winning industries and selling past losing industries remains profitable after standard controls.

**Method.**

- **Sample.** U.S. equities from CRSP, July 1963 to July 1995, grouped into 20 value-weighted SIC industry portfolios.
- **Signal.** Trailing 6-month and 12-month industry returns used to rank winning and losing industries.
- **Controls.** Compares industry momentum against size, book-to-market, individual stock momentum, and cross-sectional return dispersion.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Industry momentum strategy | Significant positive excess returns | Unverified from gated PDF. Survives size, value, and stock-momentum controls |
| Individual momentum after industry control | Substantially weaker | Industry component explains a major share of stock momentum |

## Where the claims go beyond the evidence

- **Single-sector focus:** Conditioning one high-beta stock (`AMD`) on its own sector ETF (`SMH`) is a time-series gate, not a 20-industry cross-sectional long-short book.
- **Crash risk:** Industry momentum suffers sharp reversals during macro regime shifts, such as the 2000–2002 dotcom bust and 2022 rate hike cycle.
- **Post-publication decay:** Sector ETFs made industry momentum cheap to trade after 1999, increasing crowding.

## Use in this repo

- **Semiconductor ETF signal:** `SMH` (`yahoo-finance`, since 2000) tracks the U.S.-listed semiconductor industry cleanly.
- **Causal test:** `amd-smh-industry-momentum` holds volatility-targeted `AMD` only when `SMH` posts a positive 63-day return ahead of `SPY`.
