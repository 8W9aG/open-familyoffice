# Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly

**Citation.** Malcolm Baker (Harvard Business School), Brendan Bradley (Acadian Asset Management), and Jeffrey Wurgler (New York University Stern School of Business). "Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly". *Financial Analysts Journal* 67(1), January/February 2011, pp. 40–54. DOI: [10.2469/faj.v67.n1.4](https://doi.org/10.2469/faj.v67.n1.4).

**Status.** **used** — explains why low-beta equity strategies work and frames `DIV`'s calm-regime stability versus crisis failure (`docs/tickers/DIV.md`).

**Read.** Read on 2026-12-27 from the published abstract, CFA Institute summary, and NYU/HBS bibliographic records. The publisher gates the full journal PDF, so exact quintile return tables remain unread. Every finding below comes from the published abstract and secondary summaries and carries that caveat.

## Summary

- **Claim.** Institutional investors evaluated against fixed market benchmarks without leverage avoid low-beta stocks, allowing behavioral demand for high-volatility lottery stocks to invert the empirical risk-return relationship.
- **Method.** The authors model a delegated portfolio manager maximizing information ratio against a fixed market benchmark under leverage prohibitions. They pair the theoretical model with long-run U.S. equity quintile sorts on trailing volatility and beta.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Empirical inversion | Long-run U.S. equity sorts on beta and volatility | Low-beta and low-volatility stocks outperform high-beta stocks on a risk-adjusted basis | Published abstract |
| Arbitrage limit | Delegated managers with fixed benchmarks | Tracking-error penalties and leverage bans discourage buying low-beta alpha | Published abstract |
| Demand pressure | Retail and institutional lottery preferences | Overconfidence and skewness preference overprice high-beta stocks | Secondary summary |
| Persistence over time | Rising institutional market share | Benchmark-driven agency frictions sustained the anomaly even as institutions grew | Secondary summary |

## Where the claims go beyond the evidence

- **Crisis-regime beta jump.** Trailing calm-market beta understates crash correlation. Leveraged income vehicles (REITs, MLPs, BDCs) can pass a trailing beta ≤ 0.85 filter in calm years and still suffer equity-like drawdowns during credit freezes.
- **Factor overlap.** Later multi-factor models (such as Fama-French five-factor profitability and investment) absorb part of the raw low-volatility alpha.
- **Unverified table precision.** Without the full PDF, exact quintile Sharpe ratios and sample cutoff dates remain unchecked.

## Use in this repo

- **Explains `DIV`'s regime split.** In calm markets (`VIXCLS` Conditions 1 and 2, 97.2% of days), `DIV` has low daily volatility (0.71% to 0.87%) and +0.05%/day drift. In crisis regimes (Conditions 3 and 4, 2.8% of days), daily volatility jumps up to 6.4x (4.48%) and mean returns plunge to −1.15%/day.
- **Motivates regime-gated and volatility-managed strategies.** Gating `DIV` on `VIXCLS`, trailing volatility, or moving-average trend directly targets the 2.8% stress tail where trailing low-beta screens fail.
