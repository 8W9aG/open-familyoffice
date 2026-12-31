# Trading and Arbitrage in Cryptocurrency Markets

**Citation.** Igor Makarov (London School of Economics) and Antoinette Schoar (MIT Sloan School of Management). "Trading and Arbitrage in Cryptocurrency Markets." *Journal of Financial Economics* 135(2), February 2020, pp. 293–319. [doi.org/10.1016/j.jfineco.2019.07.001](https://doi.org/10.1016/j.jfineco.2019.07.001). An open working paper version circulates through MIT Sloan and NBER. The authors use tick-level trade data from Kaiko across 34 exchanges in 19 countries. They release no code or replication dataset and disclose no commercial conflict.

**Status.** **Used.** This paper informs our single-venue execution assumptions for `coinbase-exchange` (`registry/datasets/coinbase-exchange.yaml`), our liquidity and spread modeling, and our caution against cross-exchange arbitrage claims without capital-transfer costs.

**Read.** Read on 2026-12-31 from the published abstract, NBER working paper summary, and secondary bibliographic records. I did not read the paywalled *Journal of Financial Economics* PDF verbatim. Headline figures below reflect the published abstract and working paper summary.

**Summary.**

- **Claim.** Cryptocurrency markets exhibit large, recurrent cross-exchange arbitrage spreads, especially across national borders where capital controls slow fiat settlement. Meanwhile, a single common order-flow component drives most aggregate Bitcoin return variance.
- **Method.** The authors collect tick-level Bitcoin, Ethereum, and Ripple trades across 34 exchanges in 19 countries from January 2017 to February 2018. They construct an arbitrage index measuring the maximum percentage price spread across exchanges at each minute. They decompose exchange-level signed order flow into a common global component and idiosyncratic exchange shocks, then regress returns on both components.
- **Findings, as the source reports them.**

| Finding | Setting | Reported figure |
| --- | --- | --- |
| Exchange coverage | Tick-level Kaiko data, 2017–2018 | 34 exchanges across 19 countries |
| Peak cross-exchange arbitrage profits | December 2017 to February 2018 | Over $1 billion (roughly $1.27 billion) |
| Cross-border vs domestic spreads | International vs same-country pairs | Cross-border spreads far wider and more persistent |
| Common order-flow variance share | Signed volume decomposition on BTC | 80% to 85% of Bitcoin return variance |
| Bull-market spread dynamics | High appreciation regimes | Regional premiums widen sharply during rallies |

**Where the claims go beyond the evidence.**

- **Short bull-run sample.** The core arbitrage profit calculation covers December 2017 through February 2018 during a peak retail frenzy. Institutional prime brokers, regulated US ETFs, and deep stablecoin rails later compressed cross-exchange spreads.
- **Frictionless arbitrage profit estimate.** The billion-dollar headline does not fully subtract international wire delays, banking rejections, counterparty default risk, or exchange withdrawal caps.
- **Unregulated venue contamination.** Several non-US venues in the 34-exchange sample later faced wash-trading findings ([crypto-wash-trading](crypto-wash-trading.md)), which can distort signed-volume estimates.
- **No out-of-sample post-2020 test.** The study predates FTX's collapse and modern institutional market making, leaving current cross-border spread persistence untested.

**Use in this repo.**

- **Single regulated venue choice.** The paper explains why `BTC-USD` in this repo uses `coinbase-exchange` alone rather than a cross-exchange composite (`registry/datasets/coinbase-exchange.yaml`). Single-venue US dollar trades avoid cross-border capital-control distortion.
- **Order-flow dominance and volatility clustering.** Because a single global order-flow shock explains 80% to 85% of Bitcoin variance, liquidity shocks hit all crypto pairs at once. This motivates volatility-managed sizing and cross-asset pairing with `GLD` and Treasuries rather than altcoin diversification.
- **No cross-exchange arbitrage strategies.** Our registry does not model multi-exchange fiat rails or counterparty settlement risk, so we do not backtest spatial crypto arbitrage.
- **Open question.** None for the protocol. Order-book spread snapshots (#2648) will sharpen single-venue cost estimates on Coinbase.
