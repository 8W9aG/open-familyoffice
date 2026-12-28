# Artificial Intelligence, Firm Growth, and Product Innovation

**Citation.** Tania Babina (Columbia Business School), Anastassia Fedyk (UC Berkeley Haas), Alex He (University of Maryland), and James Hodson (AI for Good Foundation). "Artificial Intelligence, Firm Growth, and Product Innovation." *Journal of Financial Economics*, Vol. 151, January 2024, 103745. DOI: `https://doi.org/10.1016/j.jfineco.2023.103745`. The paper uses proprietary Cognism resume and Burning Glass Technologies job-posting datasets.

**Status.** **used** — Explains why AI investment concentrates growth in ex-ante large superstar firms rather than smaller firms. It motivates `docs/tickers/ROBT.md` and relative-strength strategies that pit equal-weighted `ROBT` against market-cap-weighted technology benchmarks (`QQQ`, `SMH`).

**Read.** Read on 2026-12-28 through the published journal abstract, working-paper summary, and indexed empirical summaries. Headline one-standard-deviation growth estimates and dataset counts come from indexed summaries. Full regression tables and industry robustness appendices were not read verbatim.

## Summary

- **Claim.** Firms that invest more in AI human capital grow faster in sales, employment, and market valuation through product innovation rather than cost cutting. Those gains concentrate in ex-ante larger firms and increase industry concentration.
- **Method.** The authors measure firm-level AI investment from 2010 to 2018 using roughly 535 million Cognism employee profiles and 180 million Burning Glass job postings. They instrument firm AI hiring with historical university AI research ties to isolate causal growth effects.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Sales growth | 1 SD higher firm AI investment, 2010–2018 | `+19.5%` higher sales growth |
| Employment growth | 1 SD higher firm AI investment, 2010–2018 | `+18.1%` higher employment growth |
| Market valuation | 1 SD higher firm AI investment, 2010–2018 | `+22.3%` higher market valuation |
| Primary channel | Product patents, trademarks, and product updates | Product expansion rather than cost reduction |
| Size heterogeneity | Interaction with ex-ante firm size | Largest firms capture disproportionate share gains |

## Where the claims go beyond the evidence

- **Pre-generative-AI sample.** The sample ends in 2018, before large language models and post-2022 AI infrastructure spending reshaped software and semiconductor economics.
- **Scale bias vs. index weighting.** The paper shows that ex-ante large firms win from AI investment, which implies an equal-weighted AI basket can lag mega-cap leaders.
- **Real growth vs. stock alpha.** Higher sales and valuation growth over 2010–2018 do not prove that AI-heavy stocks earn positive future risk-adjusted returns once priced in.

## Use in this repo

- **Explains `ROBT`'s structural headwind.** `ROBT` uses a tiered modified equal-weighting scheme across roughly 110 global stocks rather than market-cap weighting. Babina et al.'s superstar-firm result explains why diluting mega-cap leaders across smaller Engagers can lag `QQQ` and `SMH` during AI capex booms.
- **Motivates relative-strength duels.** Comparing `ROBT` against `QQQ`, `SMH`, and `SPY` tests whether thematic breadth ever beats mega-cap AI concentration, or whether investors should rotate out of `ROBT` when large-cap leaders dominate.
