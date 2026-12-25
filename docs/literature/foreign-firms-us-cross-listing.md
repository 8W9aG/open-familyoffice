# Why Are Foreign Firms Listed in the U.S. Worth More?

**Citation.** Craig Doidge (Rotman School of Management, University of Toronto), G. Andrew Karolyi (Fisher College of Business, Ohio State University), and Rene M. Stulz (Fisher College of Business, Ohio State University and NBER). *Why are foreign firms listed in the U.S. worth more?* *Journal of Financial Economics*, 71(2): 205–238, February 2004. DOI: [10.1016/s0304-405x(03)00183-1](https://doi.org/10.1016/s0304-405x(03)00183-1).

**Status.** **used** — informs `docs/tickers/TSM.md` on US ADR valuation premia, governance bonding, and NYSE liquidity for foreign private issuers.

**Read.** Checked bibliographic metadata via the Crossref API on 2026-12-25. *Journal of Financial Economics* sits behind Elsevier's paywall, so this review relies on published academic summaries. The table omits unverified regression coefficients.

**Summary.**

- **Claim:** Foreign firms with US exchange ADRs (Level II and III) trade at higher valuation multiples than home peers. US disclosure and legal bonding protect minority investors.
- **Method:** Doidge, Karolyi, and Stulz compare Tobin's q across thousands of foreign firms from dozens of countries. They contrast US exchange ADRs, Rule 144A placements, OTC listings, and non-cross-listed peers while controlling for size, growth, and investor protection.
- **Findings, as the source reports them:**

| Result | Setting | Reported finding |
| --- | --- | --- |
| Exchange ADR valuation premium | NYSE and NASDAQ cross-listed foreign firms vs home peers | Statistically significant Tobin's q premium |
| Listing-type contrast | Exchange ADRs vs OTC and Rule 144A listings | Premium concentrates in exchange-listed ADRs with full SEC reporting |
| Home-market governance interaction | Firms from weaker investor-protection regimes | Larger valuation lift from US legal and disclosure bonding |
| Growth-opportunity channel | High-growth cross-listed firms | Stronger valuation premium where external capital access matters most |

**Where the claims go beyond the evidence.**

- **Selection bias in cross-listing:** Firms choosing NYSE listings already differ in quality and global ambition from non-listed peers, even after observable controls.
- **Pre-2002 sample:** The study predates Sarbanes-Oxley, modern ETF indexing, and passive global funds that can hold local shares directly.
- **Paywalled primary text:** This review did not read the Elsevier PDF verbatim and omits exact Tobin's q point estimates and sample counts.

**Use in this repo.**

- **Explains `TSM` ADR structure:** `TSM` trades as a Level III NYSE ADR (five TWSE `2330` ordinary shares per ADS) under SEC Form 20-F reporting (`docs/tickers/TSM.md`). US index inclusion (`SMH`, `SOXX`) and retail access periodically drive wide ADR premia over local Taipei shares.
- **Complements ADR reviews:** Pairs with [How Are Stock Prices Affected by the Location of Trade?](location-of-trade-twin-stocks.md) and [Multi-Market Trading and Arbitrage](adr-multi-market-arbitrage.md).
