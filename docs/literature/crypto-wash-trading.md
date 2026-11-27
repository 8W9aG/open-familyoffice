# Crypto Wash Trading

**Citation.** Lin William Cong (Cornell University and NBER), Xi Li (University of Reading), Ke Tang (Tsinghua University) and Yang Yang (University of Bristol). "Crypto Wash Trading." *Management Science* 69(11), 2023, pp. 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709). Working paper: NBER w30783. The trade data come from TokenInsight and the ranking data from CoinMarketCap, both proprietary. No code. Funders include the Kauffman Foundation, the National Natural Science Foundation of China and Ripple Labs. The authors state they have no ties to any exchange. Ripple Labs issues XRP, one of the four coins tested, and the paper doesn't discuss this.

**Status.** **Planned.** #6 holds the datasets and #9 the costs. This paper shows that most volume reported by unregulated crypto exchanges was fake in 2019, and that their prices drift with it. No code in the repo uses it yet.

**Read.** Read on 2026-11-27. The journal is behind a paywall. I read the accepted manuscript of July 2023 in the University of Reading's repository ([CentAUR](https://centaur.reading.ac.uk/113166/)), 51 pages. The typeset version may differ. A subagent extracted the text with `pdftotext` and read all of it, and read the equations and Figures 5 and 6 as page images. Nobody read the online appendix. I checked six quotes, and recomputed the averages of Table 6 and the rank effect.

## Summary

**Claim.** Wash trading, where a trader buys from and sells to themself, made up about 70% of reported volume on unregulated crypto exchanges in 2019. Exchanges do it to climb volume rankings. Regulated exchanges show none of its signs.

**Method.**

- **The data.** 448,475,535 trades on 29 centralised exchanges, 9 July to 3 November 2019, in BTC, ETH, LTC and XRP. The three regulated exchanges (Bitstamp, Coinbase, Gemini) hold New York's BitLicense. The 26 others are split by web traffic into 10 Tier-1 and 16 Tier-2 exchanges.
- **Three tests of trade sizes.** Real trade sizes follow Benford's law for first digits. They cluster at round sizes, such as 0.1 BTC, because people choose round numbers. Their large-trade tail follows a power law with an exponent between 1 and 2. Bots that fake volume tend to break all three.
- **Measuring the fake volume.** On regulated exchanges, unrounded volume is a stable function of round volume, which people trade. The fitted function predicts each unregulated exchange's real unrounded volume. Wash volume is the excess. It assumes bots make the wash trades and don't round.
- **Effects.** The rank of each exchange on CoinMarketCap against its reported volume. Weekly price gaps to the regulated exchanges against wash volume.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| All 26 unregulated exchanges | wash share of volume: exchange average, volume-weighted | 70.85%, 77.50% |
| The same, with exchange controls | the same | 60.96%, 71.43% |
| Tier-1 (includes Binance), Tier-2 | exchange average | 53.41%, 81.76% |
| Range across exchanges | wash share | 1.87% (Bitfinex) to 99.99% (Bgogo) |
| Regulated exchanges, each left out in turn | wash share | under 5% |
| Regulated exchanges | tests passed | all |
| CoinMarketCap rank against reported volume | Spearman correlation | −0.995 |
| One standard deviation more wash volume | weekly return, then the next week | +0.63%, −0.42% |
| Exchanges over five years old, the rest | wash share | 47.83%, 81.32% |

My recomputation agrees with Table 6's averages, and the median of 79.1%.

## Where the claims go beyond the evidence

**The rank effect is stated twice, differently.** The introduction says 70% wash volume moves an exchange "up by 46 positions". The body says "more than 25". The paper's own fit, 19.202 ranks per log unit of volume, gives 23 positions.

**"Inflates volume by over 70%" misstates the share.** A 70% fake share means reported volume is about 3.3 times the real volume, not 1.7 times.

**The estimate rests on one assumption.** It assumes real bot trading on an unregulated exchange relates to round volume as on three regulated ones. Traders who choose regulated exchanges may differ. The authors call the estimate "a first-order benchmark".

**The counts in the text don't match the tables.** The text says 90% of Tier-1 exchanges resemble a power law, and elsewhere only half do. Table 4 shows 5 of 10 pass in all coins. It names Gateio as passing, but Table 4 marks it failing in three of four coins. It says "twelve Tier-2 exchanges", where the sample has 16.

**The dollar totals are extrapolations.** The paper gives "over $4.5 trillion" of spot and "$1.5 trillion" of derivatives wash trading in early 2020. These extend 2019 estimates on four spot pairs to other periods and markets. Derivatives weren't tested.

**The Benford p-values ignore the sample size.** The χ² is computed on frequencies, not on the millions of trades. The price effect of "3.22%" multiplies a coefficient on log volume by a share, which mixes units.

**Credit.** The authors state that wash traders can learn the tests and evade them, and that any single test has false positives and negatives. They bootstrap their estimates, check them on the regulated exchanges, and add controls for exchange characteristics.

## Use in this repo

**Don't trust reported crypto volume.** A strategy that uses volume, turnover or a liquidity rank from an unregulated exchange may be using mostly fake trades. #6 should record, for each crypto dataset, the venue and whether it is regulated. A strategy should say which volume it uses.

**Take prices from regulated venues or a composite.** Unregulated exchanges' prices rise with wash volume and revert the next week. A backtest priced on one of them can trade on a fake move. The paper treats the regulated exchanges' price as fair.

**Don't size trades from reported volume.** The cost model (#9) can't take market depth or slippage from volume on an unregulated exchange. Real volume may be a quarter of it, so the market impact of a trade is larger.

**Rankings are no guide.** Volume-based exchange rankings reward wash trading. A strategy that picks venues should pick by regulation and by order-book depth, not by rank.

**The paper is a 2019 snapshot.** Exchanges and ranking sites changed after 2019, and a 2019 share doesn't transfer to today. The trade-size tests are cheap, so the repo can run them on its own trade data before it trusts a venue.

**A question for the maintainer.** Should crypto strategies in the repo use only data from regulated exchanges, or also unregulated ones after they pass the paper's trade-size tests?
