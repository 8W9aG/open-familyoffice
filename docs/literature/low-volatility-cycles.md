# Low-Volatility Cycles: The Influence of Valuation and Momentum on Low-Volatility Portfolios

**Citation.** Luis Garcia-Feijóo (Florida Atlantic University), Lawrence E. Kochard (University of Virginia Investment Management Company), Rodney N. Sullivan (AQR Capital Management), and Peng Wang (AQR Capital Management). "Low-Volatility Cycles: The Influence of Valuation and Momentum on Low-Volatility Portfolios." *Financial Analysts Journal* 71(3), May/June 2015, pp. 47–60. DOI: <https://doi.org/10.2469/faj.v71.n3.2>. No public code or data archive accompanies the article. Two authors worked at AQR Capital Management.

**Status.** **used** — `docs/tickers/SPLV.md` and the `splv-*` strategy family use this paper to motivate momentum and relative-strength rotation rules around low-volatility equities.

**Read.** Read on 2026-12-28 from the published *Financial Analysts Journal* abstract and AQR Research summary pages. The full journal PDF sits behind a publisher gate, so individual subperiod tables and regression t-statistics were not inspected verbatim.

## Summary

- **Claim.** Low-volatility equity performance is cyclical rather than constant. Starting valuations and prevailing momentum regimes strongly govern when low-volatility portfolios outperform or lag the broad market.
- **Method.** The authors examine U.S. low-volatility and low-beta equity portfolios, including both long-only and beta-neutral implementations, across market cycles. They measure time-varying exposures to value, size, and momentum, and condition subsequent low-volatility performance on initial valuation spreads and momentum regimes.
- **Findings, as the source reports them.**

| Setting | Result |
| --- | --- |
| Long-term performance profile | Low-volatility outperformance is time-varying and occurs in distinct multi-year cycles rather than steadily. |
| Role of high-risk stocks | The severe underperformance of the highest-risk equity quintile drives much of the historical spread. |
| Valuation and momentum conditioning | Low-volatility portfolios perform best when starting valuations are reasonable and momentum favors defensive stocks. |
| Crowded peaks | Buying low-volatility equities after a rush to safety leaves investors exposed to valuation compression and prolonged lag. |

*Note: Exact decile spreads, Sharpe ratios, and conditional regression coefficients sit behind the publisher gate, so we omit them here.*

## Where the claims go beyond the evidence

- **Long-short vs. long-only ETFs.** Beta-neutral academic portfolios can short expensive high-volatility stocks, whereas a long-only ETF like `SPLV` captures only the defensive leg.
- **No trading-cost model in factor timing.** Rotating in and out of low-volatility equities on valuation or momentum signals adds turnover and tax drag. Tests must measure those costs net of spreads and taxes.
- **Sample boundary.** The published study ends before the post-2015 mega-cap technology cycle and the 2022–2023 interest-rate shock.

## Use in this repo

- **Motivates relative-strength duels.** Rather than assuming `SPLV` is a permanent buy-and-hold shelter, our `splv-*` suite tests relative-strength duels pitting `SPLV` against `SPY`, `QQQ`, `SCHD`, and `VIG`.
- **Motivates trend and regime timing.** We test whether absolute trend filters, VIX regime gates, and Treasury-yield caps improve `SPLV` risk-adjusted returns and drawdown control across post-2011 cycles.
