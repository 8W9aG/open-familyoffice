# Just how good an investment is the biopharmaceutical sector

**Citation.** Richard T. Thakor, Nicholas Anaya, Yuwei Zhang, Christian Vilanilam, Kien Wei Siah, Chi Heem Wong, and Andrew W. Lo (University of Minnesota and MIT Sloan School of Management). "Just how good an investment is the biopharmaceutical sector?" *Nature Biotechnology*, Vol. 35, No. 12, pp. 1149–1157, December 2017. [DOI 10.1038/nbt.4023](https://doi.org/10.1038/nbt.4023).

**Status.** **used**. The report [IBB](../tickers/IBB.md) and the `IBB` strategy suite use this paper's empirical separation of commercial pharmaceutical returns from high-beta, outlier-driven biotechnology returns.

**Read.** Read on 2026-12-25 via web search summaries of the *Nature Biotechnology* publication and MIT/UMN working-paper summaries. Full tables and supplementary regression appendices remain unread.

**Summary.**

- **Claim:** Treating biopharma as one asset class hides a sharp divide. Commercial pharmaceutical portfolios deliver higher risk-adjusted returns with lower betas, whereas biotechnology portfolios depend heavily on a few extreme outliers and carry betas above 1.0.
- **Method:** The authors examine 1,066 publicly traded US biopharmaceutical firms from 1930 to 2015 using CRSP and Compustat data. They apply k-means clustering on R&D intensity, cash holdings, profitability, and age to separate pharma from biotech. Then they measure portfolio returns, Sharpe ratios, and CAPM betas.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| :--- | :--- | ---: |
| Universe size | Public US biopharma firms, 1930–2015 | 1,066 firms |
| Long-term sector excess return | Biopharma versus broad market, 1980–2015 | ~+3%/yr |
| Biotech systematic risk | Biotech portfolio CAPM market beta | > 1.0 |
| Biotech return volatility | Biotech portfolio monthly standard deviation | ~10%/mo |
| Risk-adjusted contrast | Pharma versus biotech Sharpe ratios | Pharma higher |

**Where the claims go beyond the evidence.**

- **End-of-sample regime shift.** The sample ends in 2015 at the peak of the 2011–2015 biotech bull market, before the 2021–2025 rate-hiking drawdown that hit unprofitable biotech valuations.
- **Clustering sensitivity.** Separating pharma from biotech with k-means on accounting ratios introduces boundary choices that shift as profitable biotech firms mature into large-cap drugmakers.
- **No trading-cost or tax model.** The portfolio comparisons measure gross CRSP returns without bid-ask spreads, ETF fees, or UK offshore fund taxes.

**Use in this repo.**

- **Motivates IBB versus pharma and broad-equity rotation.** `IBB` holds mature, profitable biotech leaders (`AMGN`, `GILD`, `REGN`) alongside earlier-stage firms, placing it between pure pharma (`JNJ`, `LLY`, `MRK`) and equal-weighted small-cap biotech (`XBI`).
- **Tests the beta and outlier claim directly.** Our `IBB` strategies test whether switching between `IBB`, `XBI`, defensive pharma (`JNJ`), and hard assets or bonds improves Sharpe and drawdown relative to holding `IBB` outright.
- **Complements existing healthcare reviews.** Together with [financial-health-economics.md](financial-health-economics.md) and [rd-stock-valuation.md](rd-stock-valuation.md), this paper anchors the repo's healthcare factor coverage.
