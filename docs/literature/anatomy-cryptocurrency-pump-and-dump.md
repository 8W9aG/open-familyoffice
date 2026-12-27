# The Anatomy of a Cryptocurrency Pump-and-Dump Scheme

**Citation.** Jiahua Xu (EPFL, Imperial College London and Harvard University) and Benjamin Livshits (Imperial College London, UCL Centre for Blockchain Technologies and Brave Software). "The Anatomy of a Cryptocurrency Pump-and-Dump Scheme." *Proceedings of the 28th USENIX Security Symposium*, 2019, pp. 1609–1625 ([doi.org/10.5555/3361338.3361450](https://doi.org/10.5555/3361338.3361450)). Preprint: [arXiv:1811.10109](https://arxiv.org/abs/1811.10109) (v1 on 25 November 2018, v2 on 17 August 2019). The arXiv v1 date is 2018, while the published venue and v2 are 2019. No code repository or dataset download exists. The paper links an interactive timeline on [RPubs](http://rpubs.com/xujiahuayz/pd) and names R packages `randomForest` and `glmnet`. No funding or conflict disclosure appears in the paper.

**Status.** **Not applicable.** Memecoins are untradable in this repo (#1713), and the repo does not front-run coordinated pump-and-dump schemes on unregulated altcoin exchanges. The paper's backtest also suffers from snapshot look-ahead bias and an unexecutable exit rule, though its organiser-profit gap supports #4560.

**Read.** Read on 2026-12-28. A subagent fetched the arXiv abstract page, the full arXiv v2 LaTeX source, and the compiled PDF. It read the abstract, Sections 1–5, 8–9, the Appendix, all footnotes, and Tables 1–5 verbatim. It also inspected PDF pages 4–14 visually to read exact plot numbers from Figures 4–16. Nobody read the v1 PDF, the RPubs chart, or the authors' unlinked code and raw API dumps.

## Summary

**Claim.** Organised Telegram channels ran hundreds of cryptocurrency pump-and-dump schemes in 2018–2019, generating roughly \$50 million in artificial trading volume. Pre-pump price and volume moves, together with market cap, let a random forest predict target coins and earn 60% in a simulated test.

**Method.**

- **Pump discovery.** The authors take PumpOlymp's directory of 358 Telegram channels and pull event lists plus 15-minute post-announcement tick histories. They discard events without a countdown and coin announcement, and merge co-organised announcements within three minutes on the same coin and exchange.
- **Data.** 412 unique pumps across 266 coins on Binance, Bittrex, Cryptopia and YoBit from 17 June 2018 to 26 February 2019, BTC pairs only. Hourly OHLCV data come from CryptoCompare, and market caps come from a single CoinMarketCap snapshot on 5 November 2018.
- **Organiser profit estimate.** Because exchange ticks lack trader IDs, the authors assume organisers buy right before the pump and post sell orders ahead of it. They assume outsiders buy from organisers on the way to the peak and trade among themselves on the way down.
- **Prediction models.** On 180 Cryptopia pumps (31 of 211 dropped for missing delisted-coin data), the authors build 53,208 pump-coin rows (0.3% positive). They split chronologically into 60 training, 60 validation and 60 test pumps (19 June 2018 to 11 January 2019). They compare three stratified random forests (`RF1`–`RF3`) against three LASSO binomial GLMs (`GLM1`–`GLM3`) over 54 features. The features include 46 hourly return, volume and volatility measures up to one hour before announcement, plus eight static coin and exchange fields.
- **Trading rule.** When a Telegram channel announces a pump time on Cryptopia, score every listed coin with `RF1`. One hour before the coin announcement, buy every coin with predicted likelihood above 0.3, sizing each order as `0.37 BTC × score`. The simulation assumes 0% return on false positives and 50% of realised `(high − open) / open` on true positives.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| 412 pumps, 4 exchanges, 8 months | Total 3-hour pump volume vs 3-hour pre-pump | 8,793 BTC vs 943 BTC (9×, ~\$50M at \$5,715/BTC) |
| Exchange share of 412 pumps | Cryptopia, YoBit, Binance, Bittrex | 211 (51%), 112 (27%), 68 (17%), 21 (5%) |
| Exchange share of 8,793 BTC pump volume | Binance, Bittrex, Cryptopia, YoBit | 8,220, 384, 167, 22 BTC |
| Repeat targets across 412 pumps | Coins pumped more than once on same exchange | 146 (35%) |
| 5 November 2018 snapshot | Market cap of pumped coins | 1 to 27,600 BTC, 50% below 100 BTC |
| Telegram post views vs pump gain | Pearson correlation | −0.162 |
| `BVB` case study, Cryptopia, 14 Nov 2018 | Time from announcement to peak, drop below open | 18 seconds (35 to 115 Sat), 3.5 minutes |
| 348 pumps with price data | Estimated organiser net profit and mean return | 199.52 BTC (~\$1.1M), 18% |
| Organiser profit by exchange | Binance, Cryptopia, YoBit, Bittrex | 148.97 (15%), 44.09 (57%), 5.54 (52%), 0.92 BTC (7%) |
| Cryptopia train set (`n = 17,138`, 60 true) | ROC AUC: `RF1`–`RF3` vs `GLM1`–`GLM3` | 0.948, 0.9515, 0.9411 vs 0.8794, 0.7082, 0.6337 |
| Cryptopia validation set (`n = 18,055`, 60 true) | ROC AUC: `RF1`, `RF2`, `RF3` | 0.9152, 0.9115, 0.9109 |
| Cryptopia test set (`RF1`, threshold 0.3, 11 weeks) | Confusion matrix: TP, FP, FN, TN | 9, 0, 51, 18,135 (100% precision, 15% recall) |
| Cryptopia test set (9 trades, 7 coins) | Gross return: BTC gained / BTC invested | 60% (0.96 / 1.61 BTC) |

Pre-pump abnormal returns cluster most strongly one hour before the announcement. In `RF1`–`RF3`, the top features by Gini decrease are `caps`, `return1h`, `return48h`, `return3h`, `return12h` and `volumeto1h`. In `GLM3`, `return1h` is the only surviving feature (coefficient +5.02).

## Where the claims go beyond the evidence

**The top predictor leaks future data.** Market cap (`caps`) ranks first in `RF1`, `RF2` and `RF3`, yet it comes from one CoinMarketCap snapshot on 5 November 2018. The model feeds that November snapshot into every training pump (June–September), every validation pump (September–October), and early test pumps. Five exchange-metadata features (`rating`, `WithdrawFee`, `MinWithdraw`, `MaxWithdraw`, `MinBaseTrade`) are also single snapshots.

**The exit rule is not executable.** The test assumes a trader sells every true positive at half the realised peak gain and exits every false positive at zero loss. The authors test no limit-order, trailing-stop or time-exit rule. A Cryptopia pump can peak in 18 seconds and fall below its open in 3.5 minutes. No live rule captures half that peak without knowing it ex post.

**The simulation omits costs, spread and slippage.** The text calls Cryptopia's 0.2% fee negligible and omits it from Table 4. It models no bid-ask spread, order-book depth, failed fills or price impact on illiquid coins whose median market cap is under 100 BTC.

**The test result rests on nine trades.** Across 11 weeks, `RF1` takes nine trades on seven coins (`OSC` and `MAGN` appear twice each). One trade (`OSC`, 13 November 2018) provides 0.36 of the 0.96 BTC profit, or 37.5% of the total. The authors report no random seeds, confidence intervals, p-values, Sharpe ratio, drawdown or null trading baseline.

**Survivorship and venue failure cut the sample.** The Cryptopia dataset drops 31 of 211 pumps (14.7%) because delisted coins lack data. Cryptopia itself suffered a hack in January 2019 and entered liquidation on 15 May 2019.

**Organiser profit is an assumption, not a measurement.** Exchange tick data have no account IDs. The 199.52 BTC organiser profit and 18% return follow directly from assuming organisers buy before the pump and sell all the way to the peak. VIP early-access tiers are never measured.

**Small text errors.** Figure 14b's legend prints `GLM1` twice instead of `GLM3` (AUC 0.6337). The paper reports no aggregate time-to-peak distribution. Only the `BVB` case study gives an exact peak time.

**Credit.** The authors disclose the single-snapshot market cap limit in Table 2's footnote and the missing order-book, minute-bar and trader-ID data in Section 5.6. They use a strict chronological train-validation-test split, note that large pre-pump orders cause admins to cancel pumps, and warn about exchange hack and regulatory risks.

## Use in this repo

**Do not build a pump-and-dump trading rule.** This repo marks `MEMECOINS` as `tradable: false` in `open_familyoffice/units.py`, and `docs/analyses/pumpfun.md` (#1713) treats memecoins as research only. Front-running manipulative schemes on unregulated exchanges carries acute venue-insolvency and legal risks. The paper's 60% test return also relies on look-ahead and ex-post exit assumptions that our evaluation harness (#87) would reject.

**On-chain data solve the paper's missing-ID problem.** Xu and Livshits could only estimate organiser profit by assumption because centralised exchange ticks hide wallet IDs. On Solana, `docs/analyses/pumpfun.md` (#1713) measures wallet-group profits directly from on-chain trades over 262,885 launches. Buyers after the launch slot lost 786,000 SOL (5.6% of paid-in), while creators, slot-zero buyers and transfer-only sellers gained 439,000 SOL together. Open issue #4560 joins creator-funded wallets via on-chain transfers, directly answering the question that centralised exchange data could not.

**The timing differs on launchpads.** On Cryptopia in 2018, organisers accumulated for roughly an hour before a scheduled Telegram announcement, creating a `return1h` signal. On pump.fun in 2026 (#1713), 61% of ordinary SOL-paired graduations happen within one minute of launch. Also, 75% of tokens have no trade after their first hour. An hourly pre-pump classifier does not carry over to bonding-curve launchpads.

**Reinforces point-in-time and venue rules.** The paper's `caps` leakage is a textbook reminder why point-in-time market caps and listing histories matter for crypto data. Together with `docs/literature/crypto-wash-trading.md`, it also reinforces avoiding thinly traded, unregulated altcoin venues for any live crypto strategy.

**Making the qualitative parts testable.** Two heuristic parts of the paper have testable forms in `project.md`, though neither is worth building here:

- Telegram countdown filtering fits a language model reading dated text (or a deterministic parser) tested strictly live after release.
- The organiser target-coin profile (dormant, small-cap, previously pumped) fits a point-in-time checklist. That checklist would need historical point-in-time market-cap and exchange-listing datasets not registered in this repo.
- Exchange insolvency, legal culpability and adversarial pump cancellation cannot become a sound backtest.
