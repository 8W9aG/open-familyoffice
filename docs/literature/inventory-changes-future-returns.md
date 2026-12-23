# Inventory Changes and Future Returns

**Citation.** Jacob K. Thomas (Columbia University) and Huai Zhang (University of Illinois at Urbana-Champaign). "Inventory Changes and Future Returns". *Review of Accounting Studies* 7(2–3), June 2002, pp. 163–187. [doi.org/10.1023/A:1020221918065](https://doi.org/10.1023/A:1020221918065).

**Status.** **Planned.** No current `sec-xbrl` series extracts inventory for every S&P 100 member. This review backs future inventory-cycle rules for `MU` and capital-goods equities.

**Read.** Read on 2026-12-23 from the published abstract and RePEc/ResearchGate bibliographic summaries. The publisher gates the journal PDF behind a paywall, so exact decile tables were not inspected verbatim.

## Summary

**Claim.** Inventory changes drive almost all of Sloan's (1996) accruals anomaly. Firms with large inventory increases suffer subsequent earnings reversals and negative abnormal stock returns.

**Method.**

- **Sample.** U.S. non-financial equities with Compustat annual balance-sheet and income-statement records and CRSP monthly returns.
- **Signal.** Annual change in inventory scaled by average total assets, compared against accounts receivable, accounts payable, and other accrual components.
- **Portfolio rule.** Sort stocks into deciles by inventory change and compute one-year-ahead size-adjusted hedge returns (low minus high).

**Findings, as the source reports them.**

| Setting | Reported direction | Notes |
| --- | --- | --- |
| Bottom minus top inventory-change decile | Positive annual hedge return (~9.5% to 11.4%) | Unverified from gated PDF. Dominates all other accrual components |
| Post-buildup profitability | Sharp earnings and margin reversal | Consistent with unforecasted negative demand shifts |

## Where the claims go beyond the evidence

- **Broad manufacturing sample:** The study pools all industries rather than isolating semiconductor memory, where fab lead times exceed 18 months.
- **Accounting vs. physical supply:** Dollar inventory mixes wafer volume with unit cost inflation and write-downs under lower-of-cost-or-market rules.
- **Earnings-management attribution:** Distinguishing deliberate overproduction from involuntary demand drops requires channel data absent from annual filings.

## Use in this repo

- **Existing accruals rule:** `accruals-sp100` already tests aggregate working-capital accruals on the S&P 100. Decomposing accruals into inventory changes is a direct next step.
- **Memory-cycle relevance:** In DRAM and NAND (`MU`, `SNDK`), inventory gluts precede gross-margin collapses (such as `MU`'s −9.1% gross margin in FY2023). Adding `inventory` to `sec-xbrl` would let strategies test inventory-change timing directly.
