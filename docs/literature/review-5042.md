# The Equity Performance of Firms Emerging from Bankruptcy

## Citation

Allan C. Eberhart, Edward I. Altman and Reena Aggarwal. Journal of Finance 54(5), 1855–1868, 1999. [The Equity Performance of Firms Emerging from Bankruptcy](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/0022-1082.00169).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the Wiley PDF methods, tables and sensitivity discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Investors may underestimate firms after reorganization.

**Method.** Day zero marks the first trading day upon emergence. The authors compare returns with industry and size matches and examine earnings announcements.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Firms leaving Chapter 11, 1980–1993 | 131 |
| First 200 days of returns after emergence | Mean cumulative abnormal returns of 24.6% to 138.8% across methods. Medians range from 5.1% to 8.4% |
| Subsequent earnings announcements | Significant positive reactions |

## Where the claims go beyond the evidence

**Eligibility.** Conditioning on emergence excludes liquidations. The authors check low prices and transaction cost proxies. The wide gap between means and medians warns against assuming a typical large gain. Favorable reactions support surprise but cannot eliminate risk model error.

## Use in this repo

**Connection.** `docs/tickers/NES.md` proposes buying new shares. The old shares in #5043 have different claims.

**Test.** Use Item 1.03 in `registry/datasets/sec-edgar.yaml` to identify plans. Check effective dates and new identifiers. Check `registry/datasets/alpha-vantage-prices.yaml` for first trades and subsequent delistings. Compare 200 sessions with a small company fund.
