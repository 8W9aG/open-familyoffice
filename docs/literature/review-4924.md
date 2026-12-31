# The Long-Run Performance of Initial Public Offerings

## Citation

Jay R. Ritter. Journal of Finance 46(1), 3–27, March 1991. [The Long-Run Performance of Initial Public Offerings](https://site.warrington.ufl.edu/ritter/files/The-Long-Run-Performance-of-Initial-Public-Offerings-1991-03.pdf#page=1).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the journal PDF sample, event time methods, performance and cohort discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Young issuers in busy listing years account for much of the underperformance after the first trading day.

**Method.** Ritter starts at the first close. He compares buy and hold wealth with firms matched on industry and equity value. Event months contain 21 trading days.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| US offerings in 1975–84 | 1,526 common stocks |
| Three-year average total return | 34.47% for offerings versus 61.86% for matches |
| Cumulative matched abnormal performance | Slight gain over the first two months. Falls to −29.13% by month 36, t statistic −5.89 |
| Issue years with wealth relative below one | Five of ten |

## Where the claims go beyond the evidence

**Different estimands.** Rebalanced abnormal returns differ from buy and hold wealth. Matching on size cannot isolate age or growth optimism. The paper supplies no borrow schedule for a live short.

## Use in this repo

**Connection.** `docs/tickers/PS.md` discusses listing risk. `registry/strategies/new-listings-short.md` and its drift variant target days 100–200. The three-year comparison cannot establish that interval.

**Test.** Match on issue year, company age, equity value and industry. Use `registry/datasets/sec-edgar.yaml` for filing dates. Retain delistings and borrow failures and measure net returns only on the proposed days.
