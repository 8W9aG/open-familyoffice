# The Volatility Effect Revisited

**Citation.** David Blitz (Robeco), Pim van Vliet (Robeco), and Guido Baltussen (Robeco and Erasmus University Rotterdam). "The Volatility Effect Revisited." *The Journal of Portfolio Management* 46(5), Quantitative Special Issue 2020, pp. 45–63. Working paper: SSRN 3442749 (<https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3442749>). No public code archive accompanies the article. All three authors work at Robeco, which manages low-volatility equity funds.

**Status.** **used** — `docs/tickers/SPLV.md` and the `splv-*` strategy family use this paper alongside `the-volatility-effect.md` and `understanding-defensive-equity.md` to weigh competing explanations of low-volatility returns.

**Read.** Read on 2026-12-28 from the Erasmus University repository abstract, SSRN abstract, and published secondary summaries of the 2020 article. The full journal PDF sits behind a publisher gate, so exact decade-by-decade tables and spanning t-statistics were not inspected verbatim.

## Summary

- **Claim.** The low-volatility effect persists across nearly a century of U.S. data starting in 1929 and across global equity markets. Neither standard equity factors nor interest-rate sensitivity fully explain it away.
- **Method.** The authors extend empirical low-volatility tests back to January 1929 in the U.S. and across global developed and emerging markets. They test spanning regressions against size, value, profitability, investment, momentum, and interest-rate factors, and compare generic low-volatility indexes with multi-factor conservative portfolios.
- **Findings, as the source reports them.**

| Setting | Result |
| --- | --- |
| U.S. long-horizon sample (from 1929) | Low-volatility portfolios deliver higher risk-adjusted returns across decades and market regimes. |
| Factor and rate spanning | Size, value, profitability, and interest-rate exposure do not fully explain the volatility effect. |
| Generic index vulnerability | Rigid, narrow low-volatility indexes face crowding, valuation bloat, and index-arbitrage risk. |
| Multi-factor combination | Pairing low volatility with value and momentum improves risk-adjusted performance over pure volatility screens. |

*Note: Exact annualized Sharpe ratios, factor alphas, and decade return tables sit behind the publisher gate, so we omit them here.*

## Where the claims go beyond the evidence

- **Commercial alignment.** All three authors work at an asset manager specializing in enhanced multi-factor low-volatility strategies, which aligns with their critique of generic low-volatility indexes.
- **Tension with Novy-Marx (2014).** `understanding-defensive-equity.md` argues that size, value, and profitability span defensive equity alpha. The disagreement rests on sample construction, weighting, and micro-cap inclusion.
- **Live ETF implementation.** Even if a 1929–2018 factor sort earns positive alpha, a single-factor ETF like `SPLV` charges 25 bps. It holds 100 large-cap stocks and trades quarterly without valuation or momentum filters.

## Use in this repo

- **Frames the single-factor ETF test.** `SPLV` represents the exact generic low-volatility index that Blitz et al. warn can suffer from crowding and valuation drift.
- **Motivates multi-signal and cross-asset overlays.** Our `splv-*` strategies test whether adding momentum duels, volatility targeting, rate filters, or cross-asset diversification (`GLD`, `TLT`) overcomes the limits of a pure low-volatility index ETF.
