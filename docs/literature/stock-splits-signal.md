# What Do Stock Splits Really Signal?

**Citation.** David L. Ikenberry (Rice University), Graeme Rankine (Thunderbird), and Earl K. Stice (Rice University). "What Do Stock Splits Really Signal?". *Journal of Financial and Quantitative Analysis* 31(3), September 1996, pp. 357–375. [doi.org/10.2307/2331396](https://doi.org/10.2307/2331396).

**Status.** **Planned.** Closes #1369. `docs/tickers/SNDK.md` cites this study after `SNDK`'s eight-for-one split on 2026-11-20. We build a cross-sectional post-split drift test (`sp100-post-split-drift`) on the S&P 100.

**Read.** Read on 2026-12-22 from the published abstract and Elsevier Pure bibliographic record. The full PDF is behind a journal paywall, so sub-period tables and cross-correlation adjustments were not inspected verbatim.

## Summary

**Claim.** Managers split shares to signal private optimism about future earnings while keeping prices inside a preferred trading range. The market underreacts to the signal, producing positive excess returns for one to three years.

**Method.**

- **Sample.** 1,275 two-for-one stock splits by NYSE and AMEX firms.
- **Event window.** Announcement-day abnormal returns plus buy-and-hold excess returns over one-year and three-year horizons after the split.
- **Benchmark.** Size- and book-to-market-matched reference portfolios.

**Findings, as the source reports them.**

| Horizon | Mean excess return | Setting |
| --- | ---: | --- |
| Announcement window | +3.38% | 1,275 two-for-one splits |
| Year 1 post-split | +7.93% | Matched-firm excess return |
| Years 1 to 3 post-split | +12.15% | Cumulative matched-firm excess return |

## Where the claims go beyond the evidence

- **Announcement vs. effective date:** The paper's initial 3.38% return occurs at the board's announcement date, whereas free price feeds (`yahoo-finance`) record only the ex-date (`Stock Splits`).
- **Pre-1996 sample and decay:** The sample predates decimalization, fractional-share retail brokerages, and 30 years of post-publication crowding.
- **Event clustering:** Splits cluster in bull markets, so buy-and-hold returns across overlapping one-year windows are cross-sectionally correlated.
- **Selection on winners:** Most splits follow strong multi-year rallies, which mixes split signaling with medium-term price momentum. `SNDK`'s November 2026 split after a 68% drawdown is an unusual counter-example.

## Use in this repo

- **Data availability and #3562:** `open_familyoffice/data/markets/actions.py` reads `Stock Splits` from `yahoo-finance`, giving the ex-date rather than the announcement date. Issue #3562 must be fixed so split-day bars do not lose their closing prices (as happened to `SNDK` on 2026-11-20).
- **Testable rule:** We can test a 12-month post-split drift strategy across S&P 100 stocks from each split's ex-date. The test checks whether excess return survives post-1996 and after costs.
- **Announcement-date upgrade:** Capturing the 3.38% announcement return would require registering SEC 8-K Item 8.01 or corporate-action announcement dates.
