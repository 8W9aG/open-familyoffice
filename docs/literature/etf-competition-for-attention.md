# Competition for Attention in the ETF Space

**Citation.** Itzhak Ben-David (Ohio State University and NBER), Francesco Franzoni (USI Lugano and Swiss Finance Institute), Byungwook Kim (Ohio State University), and Rabih Moussawi (Villanova University). "Competition for Attention in the ETF Space." *The Review of Financial Studies*, Vol. 36, No. 3, March 2023, pp. 987–1042. DOI: `https://doi.org/10.1093/rfs/hhac048`. The journal page links no public code archive.

**Status.** **used** — Explains why specialized and thematic ETFs launch near valuation peaks and underperform broad benchmarks unless investors discipline exposure with trend or relative-strength filters. It motivates `docs/tickers/SOXX.md`, `soxx-qqq-relative-momentum`, and `soxx-smh-concentration-rotation`.

**Read.** Read on 2026-12-24 through published journal abstract, NBER working-paper summary, and review summaries. Headline five-year risk-adjusted performance and mechanism come from indexed summaries. Full regression tables and sub-category breakdowns were not read verbatim.

## Summary

- **Claim.** ETF issuers split into low-cost broad-index providers and higher-fee specialized-ETF providers that cater to extrapolative investor attention. Specialized ETFs underperform sharply over their first five years because issuers launch them after underlying themes become overvalued.
- **Method.** The authors classify the U.S. equity ETF universe from 1993 to 2019 into broad-based and specialized (sector, industry, and thematic) funds. They compare expense ratios, flows, retail ownership, past constituent returns, media attention, and risk-adjusted post-launch alphas over five-year horizons.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Post-launch risk-adjusted alpha | Specialized ETFs, first 5 years after inception | Approximately −30% cumulative risk-adjusted underperformance |
| Primary driver | Decomposition of alpha vs. fees and hedging | Pre-launch overvaluation of underlying holdings, not expense ratios |
| Investor clientele | Retail ownership and sentiment proxies | Higher retail share, stronger past constituent returns, and heavier media salience |

## Where the claims go beyond the evidence

- **Survivor and theme heterogeneity.** Grouping established industry ETFs like `SOXX` (launched July 2001, survived 25 years) with short-lived thematic launches mixes cyclical core industries with fad funds.
- **Post-2019 AI boom.** The sample ends in 2019, before the 2020–2026 AI capital-expenditure cycle lifted semiconductor ETFs far above broad equity benchmarks.
- **Launch timing vs. steady-state holding.** The −30% penalty applies to the first five years after launch, not necessarily to a 25-year-old sector benchmark like `SOXX`.

## Use in this repo

- **Matches `SOXX`'s early history.** `SOXX` launched on July 10, 2001 near the tail of the dot-com semiconductor bubble and suffered a −70.21% drawdown through November 2008. That seven-year lost decade fits the paper's launch-peak warning almost exactly.
- **Motivates relative-strength gating.** `soxx-qqq-relative-momentum` tests whether owning `SOXX` only when semiconductors beat broad tech (`QQQ`) avoids prolonged post-hype drawdowns. `soxx-smh-concentration-rotation` tests whether rotating between broader `SOXX` and concentrated `SMH` improves on holding both.
- **Cautions against naive thematic buy-and-hold.** Specialized ETFs carry high cyclicality and attention-driven inflows. Our protocol treats them as candidates for trend and volatility controls rather than unconditional core holdings.
