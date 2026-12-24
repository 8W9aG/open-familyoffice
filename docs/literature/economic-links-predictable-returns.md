# Economic Links and Predictable Returns

**Citation.** Lauren Cohen (Harvard Business School) and Andrea Frazzini (University of Chicago Graduate School of Business). "Economic Links and Predictable Returns". *Journal of Finance* 63(4), August 2008, pp. 1977–2011. [doi.org/10.1111/j.1540-6261.2008.01379.x](https://doi.org/10.1111/j.1540-6261.2008.01379.x).

**Status.** **Planned.** Closes #2320. `docs/tickers/SNDK.md` and `docs/tickers/HPQ.md` cite this paper for peer and customer-supplier return diffusion. We test a semiconductor peer-earnings diffusion rule (`sndk-mu-earnings-diffusion`) using `MU` and `SNDK`.

**Read.** Read on 2026-12-22 from the published abstract and public working-paper summaries (Harvard Business School, Yale, AQR). The publisher gates the journal PDF, so we mark secondary-summary numbers as unverified.

## Summary

**Claim.** Investor inattention delays the incorporation of news about economically linked firms into stock prices. A long-short portfolio buying suppliers whose major customers had strong prior-month returns earns positive monthly alpha.

**Method.**

- **Sample.** U.S. public firms linked as suppliers and principal customers in Compustat Segment Customer files, where SFAS 131 requires disclosing customers above 10% of revenue.
- **Portfolio rule.** Each month, form a customer-momentum portfolio for each supplier weighted by customer sales share. Go long the top quintile and short the bottom quintile, rebalanced monthly.
- **Baselines.** Raw returns and Fama-French three-factor and four-factor alphas, controlling for own-firm momentum and industry momentum.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Customer-momentum long-short portfolio | > 150 bp/month (~1.55% reported in summaries) | Value-weighted three-factor alpha. Exact table unverified from gated PDF |
| Direction of predictability | Customer return predicts supplier return | Not explained by own-stock or industry momentum |

## Where the claims go beyond the evidence

- **Paywalled detail not verified:** We read only the abstract and public summaries. We therefore could not check exact sample end dates, t-statistics, or transaction-cost deductions directly.
- **Asymmetry and disclosure lag:** Compustat Segment Customer disclosures appear once a year in 10-K filings. A live rule must lag each link to the 10-K acceptance date to avoid look-ahead bias.
- **Small-cap concentration and crowding:** Suppliers reporting single customers above 10% of sales skew smaller and less liquid than S&P 100 names. Post-2008 crowding likely compressed the 150 bp monthly spread.
- **Peer vs. customer links:** The paper tests customer-to-supplier links, whereas memory-chip peers (`MU` and `SNDK`) share end-market demand rather than a direct customer-supplier relationship.

## Use in this repo

- **Semiconductor lead-lag test:** `docs/tickers/SNDK.md` notes a 0.778 daily correlation between `MU` and `SNDK`, with `MU` filing 8-K Item 2.02 results five to seven weeks before `SNDK`. We can test this directly with `sec-edgar` and `yahoo-finance` without paid customer-segment data.
- **Missing point-in-time link dataset:** `open-familyoffice` has no registered Compustat Segment Customer feed. A free point-in-time substitute would parse major-customer disclosures from `sec-text` 10-K filings, tagged by acceptance date.
- **Tested on the S&P 100 (#3734):** [the spillover paper](../../papers/event-spillovers-sp100/README.md) builds that substitute from 2,725 10-Ks and finds 43 pairs of a supplier and a customer. Suppliers show no significant drift in the 5 sessions after a customer's earnings news, but the test has only 149 events.
- **Tested on 1,000 stocks a year (#3884):** [the wider paper](../../papers/supplier-spillovers-wide/README.md) finds 571 pairs in the 10-Ks of suppliers outside the S&P 100. It has 1,222 events after unusual news, and no trial passes. The mean over 5 sessions is +9 bp, from −19 to +37. The article's 150 bp a month is for a long and a short leg together. Half of it, spread evenly, is about 18 bp over 5 sessions, so the test does not refute it.
- **Causal discipline:** Any cross-firm rule must check a multi-decade semiconductor basket (`MU`, `LRCX`, `AMAT`, `NVDA`, `AMD`, `AVGO`, `INTC`, `QCOM`, `TXN`, `SNDK`) because `SNDK` alone has only seven post-spin-off quarters.
