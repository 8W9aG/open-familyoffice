# REITs Typically Post Positive Returns in Rising and Falling Interest Rate Environments

**Citation.** Edward F. Pierzak (Senior Vice President of Research, Nareit). "REITs Typically Post Positive Returns in Rising and Falling Interest Rate Environments." Nareit Market Commentary Blog, 2025-02-21. URL: <https://www.reit.com/news/blog/market-commentary/reits-typically-post-positive-returns-rising-and-falling-interest-rate>. No code or downloadable dataset accompanies the post.

**Status.** **used** — `vnq-real-yield` (`#1634`), `docs/tickers/VNQ.md`, and the `vnq-*` strategy family use this post as empirical evidence against naive rising-rate avoidance rules for equity REITs.

**Read.** Read verbatim from the live Nareit blog page on 2026-12-28. We read all text and reported quadrant statistics directly. We did not parse the two embedded scatter-plot images visually.

**Summary.**

- **Claim:** Equity REITs posted positive four-quarter total returns in nearly four-fifths of both rising and falling 10-year Treasury yield periods. Macroeconomic growth explains weak REIT returns far better than rising yields alone.
- **Method:** Splits quarterly data (Q1 1992 to Q4 2024) into four quadrants by 4Q 10-year yield changes and FTSE Nareit All Equity REITs returns. Color-codes points by four-quarter real GDP growth (low below 1%, high above 4%). Repeats the check with one-quarter yield changes and one-quarter real GDP growth (thresholds 0.25% and 1.0%) against four-quarter REIT returns.
- **Findings, as the source reports them:**

| Setting (Q1 1992 – Q4 2024) | Share of Positive REIT Periods | Avg REIT Return (Positive / Negative Quadrant) | Avg Real GDP Growth (Positive / Negative Quadrant) |
| --- | ---: | ---: | ---: |
| 4Q yield rise (59 periods, Q-I / Q-IV) | 78.0% | +19.7% / -7.9% | +3.3% / +3.2% |
| 4Q yield fall (73 periods, Q-II / Q-III) | 78.1% | +19.3% / -20.0% | +2.6% / -0.1% |
| 1Q yield rise vs 4Q REIT return | 61.8% | — | +1.0% / +0.7% |
| 1Q yield fall vs 4Q REIT return | 78.1% | — / -9.5% | +0.4% / +0.2% |

- **Recession concentration:** Twelve of the 13 low real GDP growth four-quarter periods occurred during falling yields. Seventy-five percent of those fell in Quadrant III (falling yields plus negative REIT returns).

**Where the claims go beyond the evidence.**

- **Industry trade-association authorship.** Nareit is the U.S. REIT industry advocacy organization, and the closing paragraph promotes REIT balance sheets and operational expertise. Readers must treat its framing as industry commentary rather than neutral academic research.
- **Overlapping quarterly windows without inference.** Four-quarter rolling returns and yield changes overlap by three quarters. That inflates the apparent sample size (132 overlapping quarters) with no Newey–West standard errors or hypothesis tests.
- **Contemporaneous, non-tradable conditioning.** Pairing same-period yield changes and same-period real GDP growth with four-quarter REIT returns is descriptive. Statistical agencies release real GDP (`GDPC1`) with a one-month lag and revise it repeatedly, so an investor cannot trade on contemporaneous GDP.
- **Post-2022 regime shift acknowledged only briefly.** Pierzak notes that since 2022 REIT returns have generally moved inversely with 10-year Treasury yields, which weakens the historical rising-rate narrative during inflation-driven tightening cycles.

**Use in this repo.**

- **Counter-evidence to rate-only timing.** Explains why `vnq-real-yield` (Sharpe -0.21) failed: sitting in cash whenever yields rise forfeits most of the 78% of rising-rate expansions where REITs earn strong positive returns.
- **Growth-regime implication.** Quadrant III (-20.0% average four-quarter return) shows recessions crush REITs. Credit spreads (`HYG` vs `IEF`), equity trend, or recession filters should protect `VNQ` better than a pure Treasury-yield rule.
- **Point-in-time caution for `GDPC1`.** Any strategy testing Pierzak's growth hypothesis must use market-priced growth proxies (equity trend or high-yield spreads) or lagged vintage macro series. Avoid revised contemporaneous GDP.
