# Industry Information Diffusion and the Lead-Lag Effect in Stock Returns

**Citation.** Kewei Hou (Fisher College of Business, Ohio State University). "Industry Information Diffusion and the Lead-Lag Effect in Stock Returns". *Review of Financial Studies* 20(4), July 2007, pp. 1113–1138. [doi.org/10.1093/rfs/hhm003](https://doi.org/10.1093/rfs/hhm003).

**Status.** **Used.** Backs `amd-nvda-leader-diffusion`, which tests whether GPU market leader `NVDA` leads `AMD` across weekly horizons.

**Read.** Read on 2026-12-23 from the published abstract and secondary empirical summaries. The publisher gates the final journal PDF, so detailed regression tables were not inspected verbatim.

## Summary

**Claim.** The lead-lag effect from large stocks to small stocks is primarily an intra-industry phenomenon driven by slow diffusion of industry news.

**Method.**

- **Sample.** U.S. equities from CRSP, 1963 to 2001, grouped into Fama-French industry portfolios and sorted into size deciles within each industry.
- **Tests.** Vector autoregressions and cross-autocorrelation regressions comparing intra-industry big-to-small return predictability against cross-industry predictability.
- **Asymmetry check.** Separates positive and negative lagged leader returns to test whether bad industry news diffuses more slowly.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Intra-industry big-to-small lead-lag | Statistically significant weekly lead | Unverified from gated PDF. Subsumes cross-industry size lead-lag |
| Negative vs. positive industry news | Stronger lag on negative news | Slow adjustment concentrates in bad industry shocks |
| Market structure | Stronger in concentrated industries | Neglected or less competitive industries diffuse news more slowly |

## Where the claims go beyond the evidence

- **Modern high-liquidity megacaps:** `AMD` now trades over $11 billion per day, far more liquid than the small-cap followers in Hou's 1963–2001 sample.
- **Weekly vs. intraday speed:** Algorithmic market makers and semiconductor ETFs (`SMH`) arbitrage simple weekly lead-lag faster than in the 1990s.
- **No trading-cost model:** The paper focuses on gross cross-autocorrelations rather than net after-spread and after-tax returns.

## Use in this repo

- **Semiconductor leader-follower test:** `NVDA` dominates AI GPU market share while `AMD` is the primary challenger.
- **Causal rule:** `amd-nvda-leader-diffusion` tests whether `NVDA`'s 21-day relative trend against `SPY` usefully gates volatility-managed `AMD` exposure.
