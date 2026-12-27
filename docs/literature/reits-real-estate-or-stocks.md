# Are REITs Real Estate? Evidence from International Sector Level Data

**Citation.** Martin Hoesli (University of Geneva, University of Aberdeen, and Bordeaux Ecole de Management) and Elias Oikarinen (University of Turku). "Are REITs real estate? Evidence from international sector level data." *Journal of International Money and Finance*, Vol. 31, Issue 7, November 2012, pp. 1823–1850. DOI: <https://doi.org/10.1016/j.jimonfin.2012.05.017>. No code or public data archive accompanies the paper.

**Status.** **used** — `docs/tickers/VNQ.md` and the `vnq-*` strategy family use this paper to frame `VNQ`'s dual behavior: high short-horizon equity correlation combined with long-horizon real-estate cointegration.

**Read.** Read via published abstract and academic search summaries on 2026-12-28. The full Elsevier article PDF, cointegration tables, and impulse-response plots were not read verbatim.

**Summary.**

- **Claim:** Publicly traded equity REITs co-move closely with stock markets over short horizons. Over long horizons, direct commercial real estate drives REIT performance much more closely than common equities do.
- **Method:** Estimates Vector Error-Correction Models (VECMs), variance decompositions, and impulse responses on sector-level REIT, direct property, and stock indices across three countries (U.S., U.K., Australia). Adjusts for leverage differences and macroeconomic fundamentals.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Short-horizon dynamics (U.S., U.K., Australia) | REIT returns co-move closely with general stock market sentiment and liquidity cycles. |
| Long-horizon cointegration and variance decomposition | REIT performance tracks direct real estate fundamentals far more closely than general equities. |
| Portfolio allocation implication | Securitized REITs and direct real estate act as close substitutes over long investment horizons. |

*Note: We did not read the exact cointegration coefficients or variance-decomposition shares from the paper's tables verbatim, so we omit them.*

**Where the claims go beyond the evidence.**

- **Appraisal smoothing in direct property indices.** Direct real estate benchmarks rely on periodic appraisals rather than daily transactions, which can distort short-horizon variance decompositions even after desmoothing adjustments.
- **Leverage adjustment assumptions.** Comparing levered public REITs against unlevered private property indices requires leverage scaling assumptions that vary across market cycles and property sectors.
- **Pre-modern REIT sector mix.** The sample predates the rapid expansion of digital infrastructure REITs (cell towers and data centers). Those sectors now represent a major weight in `VNQ` and behave differently from offices and malls.

**Use in this repo.**

- **Explains `VNQ`'s short-term equity beta.** In daily data, `VNQ` behaves like a mid-to-large-cap value equity basket rather than a smooth appraisal series. That explains its deep equity-like drawdowns during market panics.
- **Horizon mismatch for trading rules.** Short-horizon tactical rules on `VNQ` trade equity-market liquidity and sentiment noise rather than slow-moving property fundamentals. Longer-horizon trend, volatility-management, or cross-asset allocation rules align better with `VNQ`'s structural behavior.
- **Diversification test design.** Pairing `VNQ` with broad equities (`SPY`), gold (`GLD`), or Treasuries (`TLT`) tests whether `VNQ`'s long-horizon real-estate fundamentals still provide diversification after accounting for its short-horizon equity co-movement.
