# Do Stock Prices Fully Reflect Information in Accruals and Cash Flows About Future Earnings?

**Citation.** Richard G. Sloan (Wharton School, University of Pennsylvania). *Do Stock Prices Fully Reflect Information in Accruals and Cash Flows About Future Earnings?* *The Accounting Review*, 71(3): 289–315, July 1996. DOI: [10.2308/tar-9608042309](https://doi.org/10.2308/tar-9608042309).

**Status.** **used** — `accruals-sp100` implements a long-only S&P 100 accruals screen directly from this paper and is currently at paper trade.

**Read.** Checked bibliographic metadata via the Crossref API on 2026-12-25. *The Accounting Review* sits behind a publisher paywall, so this review relies on published secondary summaries. The table marks all numeric estimates as unverified against the primary text.

**Summary.**

- **Claim:** Earnings driven by cash flows persist longer than earnings driven by accounting accruals. Stock prices fixate on headline earnings, so low-accrual stocks outperform high-accrual stocks over the next year.
- **Method:** Sloan decomposes annual operating earnings scaled by average total assets into operating cash flows and balance-sheet accruals (changes in non-cash working capital less depreciation). He estimates first-order autoregressive persistence regressions for earnings components and forms annual size-adjusted decile portfolios sorted on accruals across US NYSE and AMEX non-financial firms.
- **Findings, as the source reports them:**

| Result | Setting | Reported value |
| --- | --- | --- |
| Cash flow persistence coefficient | Annual operating earnings regression (unverified secondary summary) | 0.855 |
| Accruals persistence coefficient | Annual operating earnings regression (unverified secondary summary) | 0.765 |
| Year-one hedge portfolio return | Long lowest-accrual decile, short highest-accrual decile, size-adjusted (unverified secondary summary) | +10.4% |
| Return concentration | Subsequent quarterly earnings announcement windows (unverified secondary summary) | Disproportionately around future earnings releases |

**Where the claims go beyond the evidence.**

- **Pre-1996 sample and post-publication decay:** The study ends before modern electronic filings and widespread quantitative adoption. Later work shows that arbitrage capital compressed the accruals premium after publication.
- **Equal-weighted small-cap tilt:** Decile sorts on NYSE and AMEX stocks weight small firms heavily. Those firms carry much higher shorting costs and tighter liquidity than S&P 100 stocks.
- **Balance-sheet accrual noise:** Computing accruals from balance-sheet changes rather than cash-flow statements adds noise. Acquisitions, divestitures, and foreign-currency shifts distort those changes.
- **Paywalled primary text:** This review could not check exact sample counts, standard errors, or subperiod tables directly from the original journal pages.

**Use in this repo.**

- **Matches existing paper-trade strategy:** `accruals-sp100` ranks S&P 100 members on low accruals from `sec-xbrl`. It is the strongest S&P 100 equity strategy containing `AAPL`, earning 22.1% a year and 0.99 net Sharpe against 0.74 for 1/N.
- **Relevance to `AAPL`:** Apple converts operating income into cash at a high rate. Fiscal 2026 operating cash flow hit $145.1 billion against $132.2 billion in net income and $9.0 billion in capex (`docs/tickers/AAPL.md`). That low-accrual cash profile aligns with the quality side of Sloan's sort.
- **Closes #2390:** This page completes the requested review for `#2390`. The repo needs no protocol or code change.
