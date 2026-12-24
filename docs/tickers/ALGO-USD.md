---
ticker: ALGO-USD
written: 2026-12-23T10:30:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  Algorand against the US dollar on Coinbase Exchange, a regulated US venue, with daily bars from
  2019-08-15. It moves with Bitcoin at a beta of 1.05, but it lost 96.92% from its 2021-09-12 peak
  to its 2026-11-20 low and has not recovered. Our store holds spot price and volume on one venue
  only, so it omits protocol staking rewards, token unlocks, and on-chain fee revenue.
sources:
  - https://algorand.co/blockchain
  - https://algorand.co/stake-your-algo
  - https://www.prnewswire.com/news-releases/algorand-names-william-herkelrath-chief-executive-officer-302873922.html
  - https://algorand.co/blog/algorand-opens-its-network-wallets-and-post-quantum-security-to-the-evm-ecosystem
  - https://algorand.co/blog/algorand-solidity-compiling-solidity-to-run-on-the-algorand-virtual-machine-with-puya
  - https://doi.org/10.1016/j.tcs.2019.02.001
  - https://academic.oup.com/rfs/article-abstract/34/3/1156/5868423
  - https://ideas.repec.org/p/nbr/nberwo/33640.html
---

## 1. What it is

`ALGO-USD` is the spot price of Algorand in US dollars on Coinbase Exchange (`registry/tickers/ALGO-USD.yaml`). The registry marks Coinbase Exchange as regulated (`registry/datasets/coinbase-exchange.yaml`). Coinbase holds New York's BitLicense, US state money-transmitter licences, UK FCA anti-money-laundering registration, and an EU MiCA licence. It is not a securities or futures exchange. The bars record Coinbase's own trades, not a multi-exchange average.

**Protocol and supply.** Algorand is a Layer-1 blockchain that uses Pure Proof-of-Stake (PPoS), designed by Silvio Micali (Chen and Micali, 2019). The protocol uses Verifiable Random Functions to select block proposers and committees from participating token holders. Blocks finalize in under three seconds without forks (`algorand.co/blockchain`). The genesis block created all 10 billion ALGO in June 2019, setting a hard supply cap of 10 billion tokens.

**Staking and consensus incentives.** In January 2025, Algorand started protocol consensus incentives (`algorand.co/stake-your-algo`). Eligible block proposers receive 50% of block transaction fees plus a Foundation treasury subsidy that starts at 10 ALGO per block. That subsidy decays by 1% every one million blocks and has Foundation funding through January 2028. Solo validators need at least 30,000 ALGO (capped at 70 million ALGO) with no lockup period and no slashing. Smaller holders can join pools or liquid staking protocols.

**Hours and liquidity.** The pair trades 24 hours a day, seven days a week. Over the last 365 days in our copy, median daily dollar volume on Coinbase was $1.30 million. That compares with $2.53 million in 2020, $38.69 million in 2021, and $3.63 million in 2025.

**Costs.** The fee model is `coinbase-advanced-us` (`open_familyoffice/costs/costs.py`). At the Intro tier (under $10,000 of 30-day volume), maker fees are 0.50% and taker fees are 0.90% per side. Those figures come from a search extract of Coinbase's fee schedule. The registry has no quoted bid-ask spread, so the harness estimates spreads from each bar's high-low range. A round trip as a taker costs 1.80% in fees alone before spread.

**Tax (`open_familyoffice/costs/tax.py`).** Spot `ALGO-USD` in our backtests pays no staking yield, so all return is capital gain or loss. The tax model treats spot crypto sales like other asset sales across five regimes. The UK matches same-day buys, then buys within 30 days, then the Section 104 pool average cost. The US, Australia, and New Zealand use first in, first out. The US model applies the 30-day wash-sale rule and its long-term rate after one year. Australia applies a 50% discount after 12 months. The UAE charges no personal tax.

## 2. Who runs it

A crypto token has no corporate chief executive, chief financial officer, or chair, and no fund manager or index provider. No SEC Form 4 insider filings exist in `sec-insiders` for `ALGO-USD`.

**Trading venue.** Coinbase Exchange controls listing, trading suspensions, and delisting for `ALGO-USD` (`registry/datasets/coinbase-exchange.yaml`).

**Protocol stewardship.** The Algorand Foundation oversees ecosystem grants, treasury allocations, and consensus reward subsidies. Staci Warden led the Foundation as chief executive officer from February 2022 until August 31, 2026. In September 2026, the Foundation appointed William Herkelrath as chief executive officer (PR Newswire, September 2026). Herkelrath previously held executive roles at Chainlink and Curv and co-founded K3 Labs.

## 3. The data

**Source.** One registered dataset: `coinbase-exchange`, symbol `ALGO-USD`, with daily and hourly bars from 2019-08-15 to 2026-12-22. The numbers block covers 2,687 daily bars with zero gaps longer than one day and zero days of zero volume.

**Known faults.**

- **Survivorship:** our series starts on Coinbase's listing date of 2019-08-15, missing trading on other venues after the June 2019 network start. Coinbase retains candles for delisted coins, so the dataset avoids delisting survivorship within Coinbase. Its universe still reflects only coins Coinbase chose to list (`registry/datasets/coinbase-exchange.yaml`, [crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)).
- **One venue:** Coinbase-only trades avoid wash trading common on unregulated exchanges ([crypto-wash-trading](../literature/crypto-wash-trading.md)). On thin days, however, one venue's close can drift from the global market.
- **Bad prints:** the pull filters spikes whose close is more than twice or less than half both neighbours when those neighbours agree within 10% (#1698). The two largest daily gains were +49.9% on 2021-09-08 ($506.6 million volume) and +38.9% on 2021-02-12 ($278.9 million volume). Both moves held afterward on heavy volume, so they are real moves.
- **Timestamps:** Coinbase daily bars run from 00:00 UTC to 00:00 UTC. US equity bars (`SPY`) close at 16:00 New York time, creating a four- to five-hour offset in cross-asset correlations.

**What our copy cannot show.** Protocol staking yields, the active staked share of supply, Foundation treasury unlocks, and on-chain transaction fees. It also lacks prices before 2019-08-15 and quoted bid-ask spreads. Strategies needing these inputs should list them under `wanted` in their spec.

## 4. How it behaves

**Span, return, and risk.** The numbers block spans 2019-08-15 to 2026-12-22 (2,686 daily returns). Annual compound return is −22.37% with annual volatility of 107.72%. The Sharpe ratio over `DTB3` is +0.28 ± 0.37. Arithmetic mean return stays positive despite negative compound growth because 108% volatility imposes heavy variance drag. The coin closed at $0.7064 on 2019-08-15 and $0.1098 on 2026-12-22.

**Largest loss.** `ALGO-USD` fell 96.92% from its peak close of $2.3787 on 2021-09-12 to $0.0732 on 2026-11-20 and remains unrecovered. Calendar-year returns from the store (2026 through 2026-12-22) show sharp boom-bust cycles:

| Year | Return |
| --- | ---: |
| 2020 | +56.1% |
| 2021 | +393.3% |
| 2022 | −89.6% |
| 2023 | +29.2% |
| 2024 | +49.8% |
| 2025 | −67.0% |
| 2026 | −0.5% |

**Against Bitcoin.** Correlation with `BTC-USD` is 0.587 across 2,686 days, with a Newey-West beta of 1.05 ± 0.05. Despite a near-unit daily beta, `ALGO-USD` steadily lost ground against Bitcoin. One ALGO bought 0.00006858 BTC on 2019-08-15 and 0.00005168 BTC at its 2021-09-12 dollar peak. By 2026-12-22, one ALGO bought 0.00000229 BTC.

**Shape of returns.** Daily return skew is +0.46 and kurtosis is 10.85 (normal = 3). Hill tail exponents are 2.96 ± 0.26 for losses and 2.63 ± 0.23 for gains, showing a heavier right tail with occasional large upward spikes.

**Autocorrelation.** Raw return autocorrelation is −0.027 at lag 1, −0.048 at lag 5, and −0.039 at lag 21 (Bartlett SE 0.019). Absolute return autocorrelation is 0.186 at lag 1, 0.135 at lag 5, and 0.118 at lag 21. Volatility clusters strongly across weeks.

**Calendar.** Friday (+0.695%, SE 0.319%) has the highest daily mean and Tuesday (−0.539%, SE 0.256%) the lowest. November (+0.724%, SE 0.443%) has the highest monthly mean and June (−0.547%, SE 0.311%) the lowest. Across 19 calendar buckets, two-standard-error gaps arise by chance, so treat these strictly as descriptions.

**Market conditions.** Across `VIXCLS` and `T10Y2Y` regimes, condition 2 covers 76.1% of days (mean +0.056%, SE 0.109%) and condition 1 covers 20.0% (mean +0.467%, SE 0.311%). Conditions 3 and 4 show negative means (−1.377% and −1.069%), but hold only 41 and 64 days with standard errors above 1.1%.

**Against other assets.** On 1,848 common trading days, `ALGO-USD` correlates 0.315 with `SPY` (beta 1.52 ± 0.15), 0.083 with `AGG` (beta 1.30 ± 0.63), and 0.110 with `GLD` (beta 0.57 ± 0.13).

**Dependency graph.** The latest build finds no usable edge into or out of `ALGO-USD`.

**Largest moves and regimes.**

- **March 2020:** −48.4% on 2020-03-12 during the pandemic liquidity shock.
- **2021 boom:** +393.3% for the year, including +38.9% on 2021-02-12, −30.5% on 2021-05-19, and +49.9% on 2021-09-08 ahead of the 2021-09-12 peak.
- **2022 bear market:** −89.6% for the year, with a −22.6% drop on 2022-05-11 during the broader crypto sell-off.
- **Late 2024 rally:** +27.9% on 2024-11-15 and +36.6% on 2024-11-29 on surging volume.
- **2025 to 2026 drawdown:** −67.0% in 2025 and −0.5% in 2026 to date, while `BTC-USD` fell 61.5% from its 2025-10-06 peak.

## 5. What drives it

- **Crypto market factor and momentum.** With a 1.05 beta to `BTC-USD`, broad crypto risk appetite dominates daily moves. Liu, Tsyvinski, and Wu (2022) show that market, size, and three-week momentum explain cross-sectional crypto returns, with momentum strongest in larger coins ([crypto-risk-factors](../literature/crypto-risk-factors.md)).
- **Asymmetric volatility.** Baur and Dimpfl (2018) find that positive shocks raise volatility more than negative shocks in most cryptocurrencies ([asymmetric-volatility-cryptocurrencies](../literature/asymmetric-volatility-cryptocurrencies.md)). `ALGO-USD`'s positive skew and heavier upper tail fit that pattern descriptively.
- **Low-volatility tilt.** Kaya and Mostowfi (2022) show that portfolios of calmer liquid coins earn higher risk-adjusted returns ([kaya-mostowfi-low-volatility-crypto](../literature/kaya-mostowfi-low-volatility-crypto.md)). At 107.72% annual volatility, `ALGO-USD` rarely sits in the calmest tier.
- **Survivorship and attrition.** Ammann and others find that roughly a third of listed coins from 2014 to 2021 died, usually at a total loss ([crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)). Multi-year drawdowns above 95% place an altcoin in the risk profile of historical casualties.
- **Proof-of-stake economics and staking carry.** Saleh (2021) models Proof-of-Stake consensus and shows that modest validator reward schedules prevent persistent forking (opened literature issue #3922). Cong, He, and Tang (2025) model staking ratios and reward rates. They find that rising staking ratios predict positive excess returns and generate cross-sectional crypto carry (opened literature issue #3921). For Algorand, the balance between treasury-subsidized staking payouts and native fee demand ahead of the 2028 subsidy sunset is a core driver.

## 6. What the project knows

No strategy holds `ALGO-USD` alone. Twenty-one strategies include `ALGO-USD` via the 14-coin `crypto-coinbase` universe or an altcoin subset. That universe covers USD coins traded on Coinbase in the 300 days to 2019-12-31, including delisted coins, less stablecoins and XRP. Net Sharpe and 1/N benchmark Sharpe come from `backtests/<id>.json`.

| Strategy | Verdict | Span | Sharpe, net | Sharpe, 1/N |
| --- | --- | --- | ---: | ---: |
| `crypto-low-volatility-monthly` | candidate | 2016 to 2026 | +1.21 | +0.64 |
| `crypto-low-volatility-liquid-monthly` | candidate | 2016 to 2026 | +1.03 | +0.64 |
| `crypto-low-skewness-quarterly` | candidate | 2016 to 2026 | +0.84 | +0.62 |
| `crypto-risk-parity-quarterly` | candidate | 2016 to 2026 | +0.73 | +0.61 |
| `crypto-52-week-high-monthly` | candidate | 2016 to 2026 | +0.70 | +0.61 |
| `crypto-reversal-quarterly` | candidate | 2016 to 2026 | +0.67 | +0.62 |
| `crypto-beat-bitcoin-quarterly` | candidate | 2016 to 2026 | +0.66 | +0.62 |
| `crypto-dying-coin-floor-quarterly` | candidate | 2016 to 2026 | +0.63 | +0.62 |
| `crypto-max-momentum-monthly` | candidate | 2015 to 2026 | +0.51 | +0.68 |
| `crypto-low-volatility-12m` | rejected | 2017 to 2026 | +0.75 | +0.62 |
| `crypto-frog-in-the-pan-quarterly` | rejected | 2016 to 2026 | +0.48 | +0.61 |
| `crypto-altcoins-btc-year-trend-weekly` | rejected | 2017 to 2026 | +0.45 | +0.25 |
| `crypto-absolute-momentum-quarterly` | rejected | 2016 to 2026 | +0.41 | +0.61 |
| `crypto-same-month-net-of-year` | rejected | 2016 to 2026 | +0.40 | +0.61 |
| `crypto-same-month-seasonal` | rejected | 2016 to 2026 | +0.31 | +0.61 |
| `crypto-fomo-week-skip` | rejected | 2017 to 2026 | +0.31 | +0.20 |
| `crypto-btc-ratio-reversion-band-daily` | rejected | 2016 to 2026 | +0.23 | +0.60 |
| `crypto-low-volatility-12m-stop` | rejected | 2017 to 2026 | +0.18 | +0.62 |
| `crypto-momentum-cross-section-3w` | rejected | 2015 to 2026 | +0.10 | +0.67 |
| `crypto-altcoins-btc-calm-weekly` | rejected | 2017 to 2026 | −0.20 | +0.22 |
| `crypto-btc-leads-laggards-weekly` | rejected | 2016 to 2026 | −0.44 | +0.58 |

**Portfolios.** Three candidate portfolios include `ALGO-USD` indirectly through their underlying crypto strategies: `crypto-monthly-founders-invvol` (net Sharpe +0.83), `crypto-monthly-paper-trades-hrp` (+0.71), and `crypto-weekly-founders-hrp` (+0.82).

**Earlier draws.** `draw-1211053146` and `draw-1214071205` listed `ALGO-USD` among suggested tickers for quarterly crypto explore draws. This is the first research report on `ALGO-USD`, and the second crypto ticker report after [XTZ-USD](XTZ-USD.md).

## 7. This quarter

### The quarter's news

`gdelt` has no series for `ALGO-USD` (`scripts/ticker_news.py ALGO-USD` reports "`gdelt` has no mention of this ticker"), so media sentiment is not applicable.

**Quarter path.** `ALGO-USD` closed at $0.1240 on 2026-09-30, fell to $0.0952 on 2026-10-31, hit its sample low of $0.0732 on 2026-11-20, and closed at $0.0792 on 2026-11-30. A December rally lifted the close to $0.1098 on 2026-12-22. For the quarter to date, `ALGO-USD` fell 11.4% while `BTC-USD` fell 42.6% (from $83,556 to $47,976).

**Material event.** On 2026-12-01 (24/7 UTC session `2026-12-01`), Algorand announced an EVM interoperability expansion (`algorand.co` blog, 2026-12-01). Pera Wallet added multichain support for ERC-20 tokens and cross-chain swaps via Exodus's XO Swap. Algorand also opened early access to the `puya-sol` Solidity compiler for the Algorand Virtual Machine (`algorand.co` Solidity blog, 2026-12-01). On the `2026-12-01` session (`scripts/ticker_news.py ALGO-USD --event 2026-12-01`), `ALGO-USD` returned +1.25% (+1.10% over `BTC-USD`, +0.41% over `SPY`). The quarter's three largest single-day rallies followed shortly after: +18.3% on 2026-12-03, +12.3% on 2026-12-04, and +23.6% on 2026-12-05.

### Ahead

Algorand slated general availability of its `puya-sol` Solidity compiler for early 2027 (`algorand.co`, 2026-12-01). Beyond next quarter, the Algorand Foundation's consensus reward subsidy runs through January 2028 (`algorand.co/stake-your-algo`), making organic fee growth a medium-term watch item.

**Delisting risk:** on 2026-11-30 Coinbase listed 847 products and had stopped 348 of them, leaving 98 of 502 coins with no live product (`registry/datasets/coinbase-exchange.yaml`). `ALGO-USD`'s median daily dollar volume dropped from $38.69 million in 2021 to $1.30 million over the last year. If Coinbase stops `ALGO-USD`, a strategy holding it cannot exit on this venue. The store marks stopped products `Delisted` (#935) so backtests see the end.

## 8. Ideas

Every pattern in this report is in-sample up to `data_through: 2026-12-22`. Any strategy built from these ideas counts as a trial in its family and cites this report and `data_through: 2026-12-22`. The harness evaluates it out of sample after that date (#1342).

- **Proof-of-stake crypto carry on regulated coins.** First add a point-in-time staking dataset for regulated Proof-of-Stake coins on Coinbase (`ALGO-USD`, `XTZ-USD`, `ETH-USD`, and peers). Rank coins monthly by staking reward rate or staking-ratio change and hold the top quartile. Source: Cong, He, and Tang (2025) on staking ratios and crypto carry (literature issue #3921). Test: against an equal-weighted basket of the same PoS coins, net of `coinbase-advanced-us` fees and spreads. Refuted if net Sharpe after 2026-12-22 fails to beat the equal-weighted basket. `data_through: 2026-12-22`.
- **Volatility-managed scaling on `ALGO-USD`.** Scale `ALGO-USD` weight inversely to its trailing 20-day realized volatility, capped at 1.0, with the rest in `DTB3`. Absolute-return autocorrelation is 0.186 at lag 1 and 0.118 at lag 21. Source: Baur and Dimpfl (2018) ([asymmetric-volatility-cryptocurrencies](../literature/asymmetric-volatility-cryptocurrencies.md)) and this report's profile. Test: against buy-and-hold `ALGO-USD` net of taker fees, counted in the `crypto-vol-managed` family. Refuted if drawdown after 2026-12-22 is not smaller or net Sharpe falls below buy-and-hold. `data_through: 2026-12-22`.
- **Three-week relative-strength switch between `ALGO-USD` and `BTC-USD`.** Hold `ALGO-USD` only when its trailing 21-day return exceeds `BTC-USD`'s by a buffer such as 5 percentage points. Exit back to `BTC-USD` when relative return turns non-positive. Source: Liu, Tsyvinski, and Wu (2022) ([crypto-risk-factors](../literature/crypto-risk-factors.md)) and this report's `ALGO-USD`/`BTC-USD` ratio history. Test: against a 50/50 mix of `ALGO-USD` and `BTC-USD` net of fees, counted in the `crypto-momentum` family. Refuted if net Sharpe after 2026-12-22 fails to beat the 50/50 benchmark. `data_through: 2026-12-22`.
- **Liquidity-screened low-volatility altcoin sleeve.** Add a rolling 90-day median dollar-volume floor to `crypto-low-volatility-monthly` so shrinking altcoins drop to bills before illiquidity or delisting strikes. Source: Ammann and others ([crypto-survivorship-bias](../literature/crypto-survivorship-bias.md)), Kaya and Mostowfi (2022) ([kaya-mostowfi-low-volatility-crypto](../literature/kaya-mostowfi-low-volatility-crypto.md)), and `ALGO-USD`'s volume decline from 2021 to 2026. Test: rerun as a revision in the `crypto-low-volatility-monthly` family. Refuted if net Sharpe after 2026-12-22 fails to match or beat the unscreened parent with lower tail risk. `data_through: 2026-12-22`.
