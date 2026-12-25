# The Earnings Announcement Premium and Trading Volume

**Citation.** Andrea Frazzini (University of Chicago Graduate School of Business) and Owen A. Lamont (Yale School of Management and NBER). *The Earnings Announcement Premium and Trading Volume.* NBER Working Paper No. 13090, May 2007. DOI: [10.3386/w13090](https://doi.org/10.3386/w13090).

**Status.** **planned** — open issue `#1365` tracks this paper, and `docs/tickers/AAPL.md` cites it alongside `pead-sp100-sue` and `pead-sp100-next-announcement`.

**Read.** Checked bibliographic metadata via the Crossref API on 2026-12-25. This review did not download the NBER PDF verbatim and draws from published summaries of Working Paper 13090. The table marks all numeric estimates as unverified against the primary text.

**Summary.**

- **Claim:** US stocks earn a large positive return premium during scheduled earnings announcement months. The premium rises with past announcement-period trading volume and reflects attention-driven buying by individual investors.
- **Method:** Frazzini and Lamont sort US stocks each month into expected announcers and non-announcers using the prior year's calendar to avoid look-ahead bias. They test equal-weighted and value-weighted portfolios back to 1927. They also link announcement returns to abnormal volume and imputed small-investor order flow.
- **Findings, as the source reports them:**

| Result | Setting | Reported value |
| --- | --- | --- |
| Annualized excess return | Long expected announcers versus non-announcers, US equities since 1927 (unverified secondary summary) | 7% to 18% a year |
| Monthly calendar premium | Expected announcement-month portfolios (unverified secondary summary) | Over 60 bps a month |
| Volume interaction | Cross-sectional sort by historical announcement volume (unverified secondary summary) | Higher past volume predicts higher premium |
| Order flow driver | Imputed small-investor buying around announcements (unverified secondary summary) | Positive net retail buying around release dates |

**Where the claims go beyond the evidence.**

- **High turnover in monthly calendar rotation:** Rotating a full equity book into and out of scheduled announcers every month creates heavy turnover. Spreads and taxes erode those net returns.
- **Crowding and modern execution:** Institutional event desks and retail options flows reshaped pre-earnings positioning after 2007, reducing simple calendar drift in mega-cap stocks.
- **Summary-only verification:** Exact sample sizes, Fama-French alphas, and post-1973 subperiod t-statistics were not read verbatim from the NBER PDF.

**Use in this repo.**

- **Complements existing earnings strategies:** The repo tests post-earnings drift in `pead-sp100-sue` (candidate, net Sharpe 0.68) and `pead-sp100-next-announcement` (rejected, net Sharpe 0.09), both covering `AAPL`. Neither isolates the pre-announcement calendar month or conditions on historical announcement volume.
- **Relevance to `AAPL`:** Apple's earnings releases draw heavy retail and media attention, making `2026-11-03` its second busiest `gdelt` day of 2026Q4 (`docs/tickers/AAPL.md`). However, our `sec-edgar` copy holds only recent Item 2.02 filings, so a long-history calendar test needs broader historical announcement dates.
- **Closes #1365:** This page completes the requested review for `#1365`.
