# The Information Content of Share Repurchase Programs

**Citation.** Gustavo Grullon (Jones Graduate School of Management, Rice University) and Roni Michaely (Johnson Graduate School of Management, Cornell University, and IDC). *The Information Content of Share Repurchase Programs.* *The Journal of Finance*, 59(2): 651–680, April 2004. DOI: [10.1111/j.1540-6261.2004.00645.x](https://doi.org/10.1111/j.1540-6261.2004.00645.x).

**Status.** **used** — informs `docs/tickers/AAPL.md` and explains the risk-reduction mechanism behind `share-count-shrink-sp100` and `sp100-buyback-capex-discipline`.

**Read.** Checked bibliographic metadata via the Crossref API on 2026-12-25. *The Journal of Finance* sits behind Wiley's paywall, so this review relies on published academic summaries. The table omits unverified numerical regression coefficients.

**Summary.**

- **Claim:** Open-market share repurchase announcements do not signal higher future operating profitability. Instead, they signal a maturing investment set, lower systematic risk, and reduced agency costs of free cash flow, which lowers the firm's cost of capital.
- **Method:** Grullon and Michaely examine US open-market share repurchase announcements against matched non-repurchasing control firms. They track post-announcement operating performance, analyst forecasts, capital expenditure, systematic risk (beta), and abnormal stock returns.
- **Findings, as the source reports them:**

| Result | Setting | Reported finding |
| --- | --- | --- |
| Future operating performance | Post-announcement profitability vs matched peers | No evidence of superior operating growth |
| Systematic risk and discount rate | Post-announcement equity beta and cost of capital | Significant decline relative to non-repurchasers |
| Free cash flow interaction | Firms with high free cash flow and low capex opportunities | Stronger positive announcement reaction |
| Market reaction speed | Post-announcement stock return drift | Investors initially underreact to the cost-of-capital drop |

**Where the claims go beyond the evidence.**

- **Announcement versus execution:** Many US firms announce open-market authorizations without completing them, whereas actual share-count reduction is only observable in later filings.
- **Pre-2004 sample regime:** The study predates zero-interest-rate debt-funded buybacks. Modern mega-cap tech firms also repurchase stock every quarter rather than in discrete announcements.
- **Paywalled primary text:** This review could not read the Wiley PDF verbatim. It omits exact sample counts, beta-change magnitudes, and t-statistics rather than recalling them from memory.

**Use in this repo.**

- **Explains `AAPL`'s capital-return engine:** Apple shrank diluted shares by 6.9% from fiscal 2023 to fiscal 2026 while keeping capex near 6% of operating cash flow (`docs/tickers/AAPL.md`). Grullon and Michaely's free-cash-flow and risk-reduction channel fits Apple far better than a one-time undervaluation signal.
- **Supports existing buyback rules:** Complements [Market Underreaction to Open Market Share Repurchases](share-repurchase-underreaction.md) (Ikenberry, Lakonishok and Vermaelen, 1995) as theoretical backing for `share-count-shrink-sp100` and `sp100-buyback-capex-discipline`.
