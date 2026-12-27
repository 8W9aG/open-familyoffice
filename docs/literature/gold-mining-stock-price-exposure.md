# The Determinants of Stock Price Exposure: Financial Engineering and the Gold Mining Industry

**Citation.** Peter Tufano (Harvard Business School). "The Determinants of Stock Price Exposure: Financial Engineering and the Gold Mining Industry." *The Journal of Finance* 53(3), June 1998, pages 1015–1052, DOI `10.1111/0022-1082.00042`. Crossref lists no retraction or correction.

**Status.** **used**. Provides the foundational empirical framework for gold mining equity beta, operating leverage, and corporate hedging in `docs/tickers/AU.md` and `AU` strategy design.

**Read.** Read on 27 December 2026 from Crossref metadata and published bibliographic abstracts of the *Journal of Finance* article. The Wiley paywall blocked direct PDF access. Published summaries verify the sample size, date span, and mean and median gold betas. Full regression tables remain unverified from the paywalled PDF.

## Summary

**Claim.** Gold mining equities exhibit an average gold-price beta near 2.0. Operating leverage, gold price levels, financial leverage, and corporate hedging drive cross-sectional and time-series differences in that exposure.

**Method.** Tufano studies 48 North American gold mining firms over quarterly periods from April 1990 through March 1994, yielding 651 firm-quarter observations. He estimates each firm's stock-price elasticity to gold price changes (gold beta) in a two-factor market-and-gold regression. He then compares empirical gold betas against discounted cash flow and option-based predictions. Cross-sectional regressions test how gold betas vary with production costs, reserves, debt, diversification, gold price level, gold volatility, and hedging ratios.

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
| --- | --- | --- |
| Sample | North American gold miners, Apr 1990–Mar 1994 | 48 firms, 651 firm-quarter observations |
| Mean gold beta | Stock return sensitivity to gold price changes | 2.21 |
| Median gold beta | Stock return sensitivity to gold price changes | 2.09 |
| Hedging and diversification | Cross-sectional regression on gold beta | Significantly lower gold-price exposure |
| Financial and operating leverage | Cross-sectional regression on gold beta | Significantly higher gold-price exposure |

## Where the claims go beyond the evidence

- **Short four-year sample.** April 1990 to March 1994 covers a narrow range of gold prices and misses multi-year gold bull and bear cycles, currency crises, and cost-inflation regimes.
- **North American focus only.** The 48-firm sample excludes South African, Australian, and emerging-market producers such as AngloGold Ashanti (`AU`). Their exposures also depend on local currencies, royalties, and jurisdiction risk.
- **Hedging practices changed structurally.** Many major gold miners unwound long-dated hedge books in the 2000s, changing realized gold betas relative to 1990–1994.
- **Paywalled tables.** Exact regression t-statistics and non-linear option-pricing diagnostics were not read directly from the paywalled PDF.

## Use in this repo

- **Sets the baseline expectation for `AU` versus `GLD`.** Tufano's ~2.1x gold beta explains why an unhedged producer like `AU` acts as a leveraged expression of `GLD`. It also carries equity-market beta and operating cost drag.
- **Motivates relative-strength and pair strategies between `AU` and `GLD`.** When gold rises and margins outpace all-in sustaining costs (AISC), `AU` can outperform `GLD`. When gold stalls or costs rise, `AU`'s leverage and equity beta cut returns.
- **No protocol change needed.** This review backs `docs/tickers/AU.md` and the `au-*` strategy suite.
