# Hedge Fund Activism, Corporate Governance, and Firm Performance

**Citation.** Alon Brav (Duke University), Wei Jiang (Columbia University), Frank Partnoy (University of San Diego), and Randall Thomas (Vanderbilt University). "Hedge Fund Activism, Corporate Governance, and Firm Performance". *The Journal of Finance* 63(4), August 2008, pp. 1729–1775. [doi.org/10.1111/j.1540-6261.2008.01373.x](https://doi.org/10.1111/j.1540-6261.2008.01373.x).

**Status.** **Used.** Motivates the governance and Elliott Management separation timeline in `docs/tickers/WDC.md` and capital-discipline tests in `wdc-capex-cycle-discipline`.

**Read.** Read on 2026-12-23 from the published abstract and bibliographic summary. The publisher gates the full journal PDF, so sub-category regression tables were not inspected verbatim.

## Summary

**Claim.** Activist hedge funds generate large positive announcement returns and lasting operating gains without subsequent return reversal, led by campaigns pushing asset sales and structural breakups.

**Method.**

- **Sample.** 1,059 activist hedge fund events involving 882 target companies in the United States from 2001 through 2006, built from Schedule 13D filings.
- **Event study.** Measures cumulative abnormal returns around the Schedule 13D filing date and checks for drift or reversal over the following year.
- **Operating metrics.** Tracks target firm return on assets, payout ratios, CEO turnover, and capital expenditure changes after activist intervention.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Filing-window abnormal return | +7% to +8% | Concentrated in the 40-day window around 13D filing |
| Post-event drift | No reversal over 1 year | Market prices real governance and payout changes |
| Strongest catalysts | Sale of firm or business strategy change | Breakups and divestitures lead announcement gains |
| Operating shifts | Higher payout, higher CEO turnover | Activists curb excess capex and return cash |

## Where the claims go beyond the evidence

- **Pre-2007 sample:** The dataset predates modern passive index ownership and multi-year activist campaigns like Elliott Management's 2022–2025 engagement at `WDC`.
- **Implementation lag:** Public investors trading after a 13D filing miss most of the initial 7% to 8% announcement jump.
- **Selection bias:** Activists choose undervalued targets with liquid balance sheets and separable assets, so outcomes blend stock picking with intervention.

## Use in this repo

- **Governance catalyst context:** Frames Elliott Management's 2022 campaign that drove `WDC`'s SanDisk spin-off, leadership overhaul, and $4.0 billion share repurchase expansion in `docs/tickers/WDC.md`.
- **Testable strategies:** Motivates capital-discipline and payout-focused testing (`wdc-capex-cycle-discipline`) alongside our existing `share-repurchase-underreaction` and `payout-yield-asset-pricing` reviews.
