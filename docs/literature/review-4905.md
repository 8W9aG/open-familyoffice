# Managed Distribution Policies in Closed-End Funds and Shareholder Activism

## Citation

M. Cherkes, J. S. Sagi and Z. J. Wang. Journal of Financial and Quantitative Analysis 49(5–6), 1311–1337, December 2014. [Managed Distribution Policies in Closed-End Funds and Shareholder Activism](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/managed-distribution-policies-in-closedend-funds-and-shareholder-activism/1C2C319193F66E1A8F7A643F48E095CC).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the Cambridge abstract and citation only on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Committing to distributions can transfer value to shareholders of discounted funds while reducing challenges to management.

**Method.** The authors study policy adoption around activist presence and compare subsequent challenges. Their mechanism allows asset sales to fund payments.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Activist presence | More adoption of payout commitments |
| Policy in force | Fewer challenges to management |

## Where the claims go beyond the evidence

**Selection.** Managers can choose the policy in anticipation of pressure. The abstract supplies no event counts, magnitude or implementable entry lag. A distribution can return capital.

## Use in this repo

**Connection.** `docs/tickers/USA.md` cites this mechanism. A fixed payout can change the opportunity behind `registry/strategies/closed-end-fund-discounts-within-type.md`.

**Test.** Use dated policy announcements and Schedule 13D filings from `registry/datasets/sec-edgar.yaml`. Compare total returns and discount changes within fund type at equal initial discounts.
