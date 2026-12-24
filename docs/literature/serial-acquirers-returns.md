# What Do Returns to Acquiring Firms Tell Us

**Citation.** Kathleen Fuller (University of Georgia), Jeffry Netter (University of Georgia), and Mike Stegemoller (University of Georgia). "What Do Returns to Acquiring Firms Tell Us? Evidence from Firms That Make Many Acquisitions." *The Journal of Finance*, Vol. 57, No. 4, pp. 1763–1793, August 2002. DOI: [10.1111/1540-6261.00477](https://doi.org/10.1111/1540-6261.00477).

**Status.** **used** — motivates serial-acquirer momentum and dispersion strategies (`pwr-industrial-grid-rotation`, `pwr-spy-infrastructure-switch`) and the corporate-strategy analysis in `docs/tickers/PWR.md`.

**Read.** Read bibliographic metadata, sample design, and headline announcement-return findings via web search summaries on 2026-12-24. We did not inspect the full PDF or sub-sample tables verbatim.

## Summary

- **Claim:** Frequent acquirers earn positive abnormal announcement returns when buying private firms or subsidiaries and negative abnormal returns when buying public targets.
- **Method:** The authors study U.S. firms completing five or more acquisitions from 1990 to 2000. They compute multi-day announcement cumulative abnormal returns (CARs) across public, private, and subsidiary targets for the same bidder.
- **Findings, as the source reports them:**

| Target type | Setting | Reported announcement CAR |
| --- | --- | ---: |
| Private targets | Frequent U.S. acquirers, 1990–2000 | +2.08% |
| Public targets | Frequent U.S. acquirers, 1990–2000 | -1.00% |
| Sample period | Multi-bidder panel, CRSP/SDC | 1990–2000 |

## Where the claims go beyond the evidence

- **Short announcement window only.** Multi-day announcement CARs capture initial market reaction rather than multi-year post-merger integration execution or goodwill write-downs.
- **1990s M&A boom sample.** Private-target liquidity discounts during 1990–2000 may narrow when private equity competes aggressively for specialty contractors.
- **Selection on serial bidders.** Firms able to execute five or more deals within a decade may already possess superior operating momentum.

## Use in this repo

- **Explains Quanta Services' craft-labor roll-up model.** Quanta Services (`PWR`) grew from regional electrical contractors into a Fortune 200 platform by acquiring private engineering and line-construction firms at private-market multiples.
- **Motivates trend and benchmark-switch tests.** Strategies `pwr-spy-infrastructure-switch` and `pwr-industrial-grid-rotation` test whether `PWR` sustains persistent outperformance over `SPY` and industrial peers.
- **Complements corporate-event literature.** This review pairs with [Merger Arbitrage Risk](merger-arbitrage-risk.md).
