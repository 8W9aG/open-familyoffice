# How Far Does a Backtest's Size Reach Into Its Market's Volume?

A backtest that trades a fixed share of a bar's volume assumes the order book can absorb that share at the quoted price. This paper asks how often that assumption binds, by market, for the 355 price strategies of an open strategy registry. No order-book history is used, because none of the project's datasets holds one. Each strategy's stored evaluation already records its largest position against the mean volume of the 20 bars before it, its fills that a 10% participation cap cut, and its fills on bars with no volume. With USD 100,000 of starting capital, 146 strategies had at least one fill cut by the cap, and 88 of the 258 strategies with volume held more than 10% of a bar's mean volume at their worst point. Crypto strategies reach the cap first: their median capacity is about USD 39,000, against about USD 12 million for equities and USD 45 million for futures. But the worst point is misleading. It falls in thin early years, such as ether's first months on Coinbase in 2016, and on wealth that compounds. Rerun year by year at USD 100,000 of current wealth, the 47 strategies whose verdict is candidate or paper trade, and that have volume at both ends, have a median capacity 373 times larger than the whole run suggests. Of 22 that fell under USD 100,000 over the whole run, one does in its last year. Every currency strategy, and 108 strategies in other markets, have fills on bars with no volume, which the cap cannot cut. We recommend the square-root impact model on volume for every market with volume, a fill of nothing on a bar with no volume, and book snapshots recorded from now on.

**Status:** Published 2026-12-20. Changes since are in the addenda at the end.

## Introduction

A backtest fills each order at a price. The simplest backtests fill any size at the bar's close, which assumes that the order book is infinitely deep. Real books are not. A large order takes more liquidity than rests near the price, so the price moves against it while it trades (Tóth et al., 2011). The depth that a strategy needs grows with its capital. So a rule that earns money with a small account can lose it with a large one.

The literature on price impact measures large orders on deep markets: futures and large stocks traded by a hedge fund or a broker (Tóth et al., 2011, and Bacry et al., 2014). Many backtests in a public registry trade thinner markets than these: small coins, newly listed coins, spin-off stocks and commodity funds. They also trade at hourly as well as daily horizons. What earlier work leaves open is a simple census. For a broad registry of strategies, how often does the size of a backtest reach a meaningful share of its market's volume, and in which markets?

This paper answers that census for one registry, and uses it to choose a depth model. The question is part of [question 16 in `docs/research-questions.md`](../../docs/research-questions.md#16-how-should-strategies-and-portfolios-deal-with-order-book-depth). The contributions are:

- A census of 355 price strategies across six markets and two horizon groups, of where a 10% participation cap binds at USD 100,000.
- A capacity for each strategy, the starting capital at which its largest position is 10% of a bar's mean volume.
- A rerun of the 55 strategies that pass the harness's first gate, which shows that the whole run's worst point understates their present capacity by a median factor of 373.
- A count of the fills that no volume cap can cut, because their bar reports no volume.
- A recommendation for the depth model of each market, the data sources that hold depth, and how size should show in a verdict.

## Related work

The square-root law is the standard model of the cost of a large order. Tóth et al. (2011) state that the impact of a metaorder grows with the square root of its size $Q$ against the daily volume $V$, scaled by the daily volatility $\sigma$ and a constant $Y$ "of order unity". In their own fund's futures trades, nearly 500,000 of them, the exponent is about 0.5 for small-tick contracts and 0.6 for large-tick ones. They also argue that most liquidity is latent: it is not in the visible book, but arrives as the price moves. Bacry et al. (2014) start from 398,812 metaorders of one European broker in 2010, executed by algorithms such as VWAP and TWAP. On a filtered subset they find an exponent of the daily participation of 0.40 to 0.54, by the fit. The law holds for $Q/V$ from a few hundredths of a percent to a few percent of the day's volume. This paper measures the participation itself, the input that such a model needs, for markets these studies do not cover.

Webster (2023) calls the square root "the general consensus" for large orders, but his own fit on Nasdaq data finds one square-root model "too concave", so the form is not settled for every market. He also writes that "the primary obstacle to scaling up portfolios is price impact".

Capacity follows from impact. Isichenko (2021) writes a strategy's profit as linear in its size less a cost that grows faster than linearly, and derives the size at which the profit is largest. Gârleanu and Pedersen (2013) show that a cost that grows with the square of the trade makes the best policy trade only part of the way to its aim. Both assume an impact model. This paper reports only the share of volume, so its capacity is a liquidity bound and not a profit bound.

Volume is a noisy proxy for depth. Cong et al. (2023) estimate that about 70% of the volume reported by unregulated crypto exchanges in 2019 was wash trading, and that regulated exchanges show under 5%. Most of the registry's crypto tickers take their bars from Coinbase, a regulated exchange, which suggests that their volume is mostly real. That study covers only four large coins in 2019, so this is an inference. Mancini et al. (2013) measure liquidity in currency markets from order flow and quotes, with an effective cost and a price impact. The project's currency data report no volume, so a currency backtest needs such measures, not a share of volume. Kalshi (n.d.) and Polymarket (n.d.) give the current book of each market but no history of it, so a backtest of a prediction market can fill only against the trades.

## Method

**The registry and the harness.** The project registers each trading rule as a strategy, with its tickers, its horizon and its rule. Its backtester, the harness, simulates each strategy from a starting capital of USD 100,000. A bar is one period of prices: one hour for an hourly strategy, and one day for every other horizon. At each rebalance, the harness turns each change of weight into a quantity, which is the change times the capital over the price. The capital compounds with the strategy's returns, so a strategy that doubles trades twice the quantity.

**The volume cap.** The harness cuts each fill to at most $p = 10\%$ of its bar's volume, and the rest of the order trades at the next bar (`fills.capped`). A bar whose volume is missing or 0 has nothing to cut against, so its fill trades in full. In the census, the cost model charges a fee and half the quoted or estimated spread on each fill, and no price impact. From protocol version 15 (#3492), each fill also pays the square-root law's impact, with $Y = 0.5$.

**The liquidity stress.** After each backtest, the harness records three measures of its run (`stress.liquidity`). The share $s$ is the largest position's size over the mean volume of the 20 bars before it, over the whole run:

$$
s = \max_{t,\,i} \frac{|w_{i,t}|\, W_t / P_{i,t}}{\frac{1}{20} \sum_{k=1}^{20} V_{i,t-k+1}}
$$

where $w_{i,t}$ is ticker $i$'s weight at bar $t$, $W_t$ the run's wealth, $P_{i,t}$ the price and $V$ the bar's volume, in shares, coins or contracts. The harness calls $s$ the share of daily volume, but for an hourly run the 20 bars are hours. The second measure counts the fills that the cap cut. The third counts the fills on a bar with no volume.

**Capacity.** Every size in the run is proportional to the starting capital $C_0$, so $s$ is too. The capacity $C^\ast$ is the starting capital at which the largest position is $p$ of its mean volume:

$$
C^\ast = C_0 \cdot \frac{p}{s}, \qquad C_0 = \text{USD } 100{,}000, \quad p = 0.10
$$

At $C^\ast$, the largest position takes one bar to leave at the cap. Below it, no fill of that position is cut. A strategy whose bars report no volume has no $s$ and no $C^\ast$.

**The data.** The study runs no new backtest for its census. Each local backtest keeps its newest evaluation, and the study reads the evaluations of 370 price strategies, run between 8 and 11 December 2026. Of these, 15 are no longer registered, which leaves 355. Each strategy's market is the market of its tickers in the registry: crypto, equities, futures, currencies (fx), commodities or bonds. A strategy whose tickers span more than one market is mixed. Commodity and bond strategies mostly hold exchange-traded funds. Equity strategies hold S&P 100 stocks, US stock funds and spin-offs.

**The rerun.** The share $s$ is a worst case over the whole run, on compounded wealth. To see when it falls, the study reruns the 55 strategies whose recorded verdict is candidate or paper trade. Each rerun uses the harness on the same local data, with the stress measure wrapped so that it also keeps the largest share of each calendar year. It keeps that share twice: on the compounded wealth, and on a wealth set back to USD 100,000. The rerun records nothing, so it adds no trial to any strategy. For each rerun strategy, its last year's capacity is $C_0 \cdot p / s_{\text{last}}$, where $s_{\text{last}}$ is the largest share in its last year at USD 100,000.

**What is not measured.** No order-book data enter the study, and no impact is charged. The figures show a liquidity bound, not a cost. Figure 2 animates the move from each strategy's whole-run capacity to its last year's, which is the change that the rerun measures. Only the two ends are measured. The motion between them is drawn.

## Where does the volume cap bind now?

The first question is how often a strategy's size reaches a share of volume that the cap cuts, with the project's own capital. Table 1 counts, for each market and horizon group, the strategies with at least one cut fill, those with a fill on a bar with no volume, and those whose largest position is past 10% of a bar's mean volume.

**Table 1.** The 355 price strategies at USD 100,000 of starting capital, by market and horizon group. *Cut* counts the strategies with at least one fill that the 10% cap cut. *No-volume fill* counts those with at least one fill on a bar with no volume. *No volume* counts those whose held bars never report volume, so that they have no share. *Past 10%* counts those whose largest position exceeds 10% of the mean volume of the 20 bars before it. The median share and capacity are over the strategies with a share.

| Market | Horizon | Strategies | Cut | No-volume fill | No volume | Past 10% | Median share | Median capacity (USD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| crypto | hourly | 12 | 12 | 12 | 8 | 4 | 2850.8% | 5,624 |
| crypto | daily or slower | 59 | 40 | 1 | 0 | 42 | 22.6% | 44,157 |
| **crypto** | **all** | 71 | 52 | 13 | 8 | 46 | 25.5% | 39,180 |
| commodities | hourly | 10 | 9 | 8 | 0 | 0 | 2.36% | 422,935 |
| commodities | daily or slower | 35 | 22 | 0 | 0 | 20 | 13.4% | 74,401 |
| **commodities** | **all** | 45 | 31 | 8 | 0 | 20 | 4.68% | 213,741 |
| bonds | hourly | 7 | 6 | 0 | 0 | 7 | 24.5% | 40,756 |
| bonds | daily or slower | 32 | 1 | 4 | 5 | 0 | 1.77% | 565,611 |
| **bonds** | **all** | 39 | 7 | 4 | 5 | 7 | 2.76% | 365,040 |
| mixed | hourly | 2 | 2 | 1 | 0 | 1 | 64.7% | 213,606 |
| mixed | daily or slower | 20 | 3 | 11 | 11 | 0 | 0.45% | 2.2 m |
| **mixed** | **all** | 22 | 5 | 12 | 11 | 1 | 1.63% | 615,238 |
| equities | hourly | 13 | 11 | 6 | 0 | 3 | 0.31% | 3.3 m |
| equities | daily or slower | 57 | 10 | 13 | 4 | 4 | 0.04% | 22.9 m |
| **equities** | **all** | 70 | 21 | 19 | 4 | 7 | 0.08% | 12.4 m |
| futures | hourly | 18 | 2 | 14 | 0 | 2 | 0.03% | 32.3 m |
| futures | daily or slower | 43 | 28 | 38 | 22 | 5 | 0.01% | 159.0 m |
| **futures** | **all** | 61 | 30 | 52 | 22 | 7 | 0.02% | 45.1 m |
| fx | hourly | 9 | 0 | 9 | 9 | 0 | – | – |
| fx | daily or slower | 38 | 0 | 38 | 38 | 0 | – | – |
| **fx** | **all** | 47 | 0 | 47 | 47 | 0 | – | – |
| all | hourly | 71 | 42 | 50 | 17 | 17 | 2.22% | 452,271 |
| all | daily or slower | 284 | 104 | 105 | 80 | 71 | 2.86% | 350,460 |
| **all** | **all** | 355 | 146 | 155 | 97 | 88 | 2.44% | 409,898 |

Crypto is the thinnest market by this measure. Of its 71 strategies, 52 had fills cut, and the median largest position was 25.5% of a bar's mean volume. Commodity strategies come next: 31 of 45 had fills cut, and 20 of the 35 daily or slower ones went past 10%. Equity and futures strategies rarely reach the cap, with median shares of 0.08% and 0.02%. Their cut fills come from a few thin tickers, such as spin-off stocks in their first days. Hourly strategies reach the cap more often than slower ones in every market with volume, because an hour's volume is a small part of a day's. The largest single fill wanted more than a million times its bar's volume. That was an hourly crypto strategy in ether's first weeks on Coinbase in 2016, when one hour traded 0.00017 ether.

A fill on a bar with no volume is the other gap in the cap. All 47 currency strategies have such fills, which is expected, because the project's currency bars report no volume. But so do 108 strategies in other markets: 52 of the 61 futures strategies, 19 equity and 13 crypto strategies among them. Every hourly crypto strategy has them, because Coinbase's hourly bars of 2015 and 2016 often report a volume of 0. In a market that reports volume, a bar of 0 means that nothing traded, yet the harness fills such an order in full.

## How much capital before the cap binds?

The census uses one capital. Figure 1 gives each strategy's capacity instead, so that a reader can see the capital at which each market starts to bind.

![Figure 1](media/markets.svg)

**Figure 1.** Each price strategy's capacity over its whole run: the starting capital at which its largest position is 10% of the mean volume of the 20 bars before it. Rows are markets, blue dots are daily or slower strategies and orange dots hourly ones. The grey line is the project's USD 100,000. Strategies with no volume, every currency strategy among them, have no dot.

The markets separate by about three orders of magnitude. The median capacity is about USD 39,000 for crypto, USD 210,000 for commodities, USD 370,000 for bonds, USD 12 million for equities and USD 45 million for futures. Figure 3 turns the same capacities into a curve. At USD 1 million of starting capital, 154 of the 258 strategies with a share would have a fill cut at their worst point, and at USD 10 million, 189 would.

![Figure 3](media/curve.svg)

**Figure 3.** The share of each market's strategies whose largest position exceeds 10% of a bar's mean volume, as the starting capital grows from USD 10,000 to USD 10 billion. The thick line is every strategy with a share. The grey line is USD 100,000.

These capacities are lower bounds. The share is the worst bar of the whole run, and the run's wealth compounds. A strategy that grew tenfold has a share ten times what its starting capital alone would give, at the same depth. The next section separates the two causes.

## Is the worst point the present?

The rerun asks when each strategy's worst share falls, and what its share is now. Figure 2 moves each of the 47 rerun strategies that have a capacity at both ends from its whole-run capacity to its capacity in its last year, measured with USD 100,000 of wealth.

![Figure 2](media/today.svg)

**Figure 2.** Animated. Each dot is one strategy whose verdict is candidate or paper trade. It starts at its whole-run capacity, as in Figure 1, and moves to its capacity in its last year with USD 100,000 of wealth. The grey dots stay at the start. A capacity beyond USD 10 billion sits at the axis's edge. Only the two ends are measured.

Of the 55 rerun strategies, 47 have a capacity at both ends. Their median capacity in their last year is 373 times their whole-run capacity, and the ratio runs from 3.3 to 8,113. Over the whole run, 22 of the 47 have a capacity under USD 100,000. In their last year only one does: `crypto-max-momentum-monthly`, at about USD 14,500, which ranks up to 14 coins, most of them small. The 27 crypto strategies move from a median of USD 37,000 to USD 21.7 million, and the 16 equity strategies from USD 17.7 million to USD 354 million. The ratio is smallest for the S&P 100 stock strategies, from 3.3 for `greenwald-epv-sp100` to 9.2 for `gross-profitability-sp100`, because their stocks were deep throughout and their wealth grew less. It is largest for `volatility-managed-spy`, at 8,113, whose run on SPY starts in 1993 and whose wealth grew about eighteenfold.

Eight rerun strategies have no capacity at one end. Four have none over the whole run, because a ticker's mean volume was 0 early in it, but do have one now: from about USD 210,000 for `crypto-vol-managed-hourly` to USD 235 million for `futures-risk-parity-commodities`. The other four hold a mutual fund or a currency pair, whose bars report no volume. The last year is the last calendar year in which the strategy held a ticker with volume: 2026 for 52 strategies, 2025 for two and 2022 for one.

So the worst point of the whole run is mostly the past. For the strategies that pass, the cap binds at the project's capital in early, thin years and on compounded wealth, not in the markets as they trade now.

## Discussion

The census answers the issue's first question by market. Equities and futures sit far below the cap at the project's capital, so the square-root law, in the range where it was measured, describes their costs. Crypto and commodity funds reach the cap at the project's capital in their worst years, and the rerun shows that their present depth is much greater. So the same law suits them too, as long as the volume is from a regulated venue. The law's $V$ and $\sigma$ are daily, so an hourly strategy's fills in one day should add up to one order, and be charged on the day's volume. Currencies need a different measure, because the project's currency bars report no volume. The literature measures currency liquidity by the effective cost and the price impact of order flow (Mancini et al., 2013). A data source of such measures, or of quotes by size, is the input there. The second is this paper's proposal.

Without a book, a fill must be priced from the bar. The study suggests three rules, in order of evidence. First, a bar with no volume in a market that reports volume should fill nothing, because no trade took place. The harness now fills such a bar in full. Second, impact should be charged on each fill from its share of the bar's volume. #699 built that model, and #3492 charges it on every fill. Third, the cap of 10% should stay as a hard bound. The square-root law was measured only up to a few percent of a day's volume, so a fill between that and the cap is an extrapolation, and the run should say so. A lower cap for thin markets is not needed once impact is charged, because impact grows with the share.

The sources of depth differ by market and by cost. Table 2 lists them. Only two are free and historical: Binance's daily files of depth in bands around the price, for its perpetual futures from 2023, and Tardis's sample of the first day of each month. The live books of Coinbase, Kalshi and Polymarket are free, so a record of them can start now, and its history then grows with each hour.

**Table 2.** Sources of order-book depth, as their own documentation states them in December 2026.

| Source | Markets | Depth | History | Access |
|---|---|---|---|---|
| [Coinbase Exchange API](https://docs.cdp.coinbase.com/) | crypto | full book, aggregated (level 2) or by order (level 3) | live only | free |
| [Binance public data](https://data.binance.vision/) | crypto perpetual futures | cumulative depth within 1% to 5% either side of the price | from 2023 | free |
| [Tardis.dev](https://docs.tardis.dev/downloadable-csv-files/data-types) | crypto, many venues | level 2 updates, top 5 or 25 levels, level 3 for Coinbase | Coinbase from 2019 | paid, with the first day of each month free |
| [LOBSTER](https://lobsterdata.com/) | Nasdaq stocks | up to 200 levels, from TotalView-ITCH | from 2007 | academic subscription |
| [Databento](https://databento.com/docs/schemas-and-data-formats/mbp-10) | US stocks, CME futures | top 10 levels, or every order | stocks from 2018, CME over 16 years | paid by volume of data |
| [Betfair historical data](https://betfair-datascientists.github.io/data/usingHistoricDataSite) | betting exchange | top 3 levels (Advanced) or the full ladder (Pro) | historical | paid, and the free tier has no depth |
| [Kalshi API](https://docs.kalshi.com/api-reference/market/get-market-orderbook) | prediction markets | the current book, all levels | live only | free |
| [Polymarket CLOB API](https://docs.polymarket.com/market-data/prices-order-books) | prediction markets | the current book | live only | free |

Portfolios need no new rule for the cap. A portfolio of price strategies is one run of the harness: it sums its strategies' weighted targets in each ticker, then trades the net change once. So the cap and the costs apply to the portfolio's net order, as the issue asks. A portfolio that mixes kinds runs each price strategy alone at the full capital, and then weights its returns. Each run's fills are cut at 10% of a bar at the full capital, so the weighted sum of two runs in one ticker stays within the cap. Their trades in one ticker do not net, so such a portfolio pays a little more in costs than it would trade.

Size should show in a verdict as a capacity, not as a second capital. The study's capacity is a liquidity bound. A cost bound needs impact, and #1382 reports the capital at which impact takes the edge (`Y=1: capacity` in a record). #3492 reruns the records with impact charged. A strategy's page can also show its present capacity at 10% of a bar, from its last year, beside the whole run's. The whole run's worst point alone would make most crypto strategies look untradable at USD 100,000, which the rerun shows is not true today.

## Limitations

- The census reads each strategy's newest stored evaluation. A strategy whose rule or data changed after its last local run is measured as it was then.
- The share is the largest position, not each trade. A strategy whose largest position is thin may trade mostly in deep tickers.
- Volume is a proxy for depth. A bar's volume counts what traded, not what rested in the book, and a quiet bar can have a deep book.
- The rerun covers only the 55 strategies that pass the first gate. The rejected strategies' present capacity is not measured.
- Hourly bars and daily bars are not comparable shares. The census reports them in separate rows for that reason.
- The census charges no impact, so no capacity here is a capacity after costs. The records after #3492 do charge it.

## Conclusion

At the project's capital, the volume cap binds mostly in crypto and commodity funds, and mostly in the thin early years of those markets. Measured today, the strategies that pass have a present capacity a median 373 times their whole run's. Equities and futures sit far from the cap. Every currency strategy trades on bars with no volume. The study recommends square-root impact on each fill's share of its bar, where volume exists, a fill of nothing on a bar with no volume, and a record of the free live books from now on.

## References

- Bacry, E., Iuga, A., Lasnier, M., & Lehalle, C.-A. (2014). *Market impacts and the life cycle of investors orders* [Preprint]. arXiv. [arXiv:1412.0217](https://arxiv.org/abs/1412.0217).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi:10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- Gârleanu, N., & Pedersen, L. H. (2013). *Dynamic trading with predictable returns and transaction costs*. The Journal of Finance, 68(6), 2309–2340. [NBER w15205](https://www.nber.org/papers/w15205).
- Isichenko, M. (2021). *Quantitative portfolio management: The art and science of statistical arbitrage*. Wiley. [ISBN 978-1-119-82132-8](https://www.wiley.com/en-us/Quantitative+Portfolio+Management-p-9781119821328).
- Kalshi. (n.d.). *Get market orderbook*. Retrieved December 10, 2026, from [docs.kalshi.com](https://docs.kalshi.com/api-reference/market/get-market-orderbook).
- Mancini, L., Ranaldo, A., & Wrampelmeyer, J. (2013). *Liquidity in the foreign exchange market: Measurement, commonality, and risk premiums*. The Journal of Finance, 68(5), 1805–1841. [doi:10.1111/jofi.12053](https://doi.org/10.1111/jofi.12053).
- Polymarket. (n.d.). *Prices and order books*. Retrieved December 10, 2026, from [docs.polymarket.com](https://docs.polymarket.com/market-data/prices-order-books).
- Tóth, B., Lempérière, Y., Deremble, C., de Lataillade, J., Kockelkoren, J., & Bouchaud, J.-P. (2011). *Anomalous price impact and the critical nature of liquidity in financial markets*. Physical Review X, 1(2), 021006. [arXiv:1105.1694](https://arxiv.org/abs/1105.1694).
- Webster, K. T. (2023). *Handbook of price impact modeling*. CRC Press. [doi:10.1201/9781003316923](https://doi.org/10.1201/9781003316923).

## Appendices

### Appendix A: Reproduce

The census reads the local backtest store, which `scripts/backtest.py` fills. The rerun appends one line per strategy to a file in that store. Then the study writes the results, and the figures are drawn from them:

```bash
uv run python scripts/order_book_depth_rerun.py <strategy>   # once for each rerun strategy
uv run python scripts/order_book_depth_study.py
uv run python scripts/paper_figures.py
```

The study is `scripts/order_book_depth_study.py`, and its yearly measure, `yearly_shares`, follows `open_familyoffice.stress.liquidity` line for line. Its tests are in `tests/test_order_book_depth.py`. The models that wrote and reviewed this paper are named in its pull request.

### Appendix B: The rerun strategies

**Table B1.** Each rerun strategy's whole-run capacity and its capacity in its last year at USD 100,000, in USD.

| Strategy | Market | Horizon | Whole run | Last year |
|---|---|---|---:|---:|
| `vwehx-200-day-trend` | bonds | weekly | – | – |
| `vwehx-curve-inversion-exit` | bonds | quarterly | – | – |
| `vwehx-lending-standards` | bonds | quarterly | – | – |
| `gold-dollar-trend-dxy` | commodities | weekly | 5.8 m | 266.1 m |
| `gold-real-yield` | commodities | weekly | 5.8 m | 286.4 m |
| `bitcoin-attention` | crypto | monthly | 336,426 | 54.5 m |
| `btc-halving-cycle` | crypto | monthly | 229,626 | 51.1 m |
| `crypto-dollar-falling` | crypto | quarterly | 12,642 | 38.2 m |
| `crypto-dollar-falling-or-trend` | crypto | quarterly | 63,930 | 38.8 m |
| `crypto-dollar-rising-half` | crypto | quarterly | 12,691 | 38.6 m |
| `crypto-dollar-rising-year` | crypto | quarterly | 23,796 | 35.8 m |
| `crypto-faber-10m` | crypto | monthly | 300,762 | 38.8 m |
| `crypto-fed-holdings-growth` | crypto | weekly | 9,671 | 21.6 m |
| `crypto-junk-rally` | crypto | monthly | 82,172 | 21.5 m |
| `crypto-lending-standards` | crypto | quarterly | 39,180 | 35.8 m |
| `crypto-low-volatility-monthly` | crypto | monthly | 122 | 542,760 |
| `crypto-m2-liquidity` | crypto | quarterly | 12,364 | 20.6 m |
| `crypto-m2-liquidity-3m` | crypto | quarterly | 12,364 | 20.6 m |
| `crypto-max-momentum-monthly` | crypto | monthly | 772 | 14,547 |
| `crypto-mayer-multiple` | crypto | quarterly | 35,583 | 20.6 m |
| `crypto-momentum-30d` | crypto | monthly | 44,157 | 21.5 m |
| `crypto-nasdaq-trend` | crypto | monthly | 16,308 | 21.5 m |
| `crypto-quality-flight-exit` | crypto | monthly | 50,650 | 21.5 m |
| `crypto-range-breakout` | crypto | daily | 36,597 | 14.0 m |
| `crypto-range-breakout-channel` | crypto | daily | 54,726 | 21.6 m |
| `crypto-real-yield-or-trend` | crypto | monthly | 110,845 | 38.8 m |
| `crypto-real-yield-shock` | crypto | monthly | 12,550 | 29.9 m |
| `crypto-vix-calm` | crypto | monthly | 12,403 | 21.7 m |
| `crypto-vol-managed` | crypto | quarterly | 67,859 | 25.3 m |
| `crypto-vol-managed-hourly` | crypto | hourly | – | 210,417 |
| `crypto-vol-managed-trend` | crypto | quarterly | 132,533 | 52.0 m |
| `crypto-vol-managed-variance` | crypto | quarterly | 75,470 | 26.4 m |
| `eth-btc-rotation-monthly` | crypto | monthly | 8,027 | 10.8 m |
| `accruals-sp100` | equities | quarterly | 11.9 m | 398.9 m |
| `asset-growth-sp100` | equities | quarterly | 26.8 m | 308.5 m |
| `equity-premium-combination` | equities | quarterly | 281.7 m | 2.8 bn |
| `equity-premium-timing` | equities | quarterly | 281.7 m | 2.8 bn |
| `equity-premium-timing-sized` | equities | quarterly | 200.3 m | 2.7 bn |
| `fomc-cycle-even-weeks` | equities | daily | 548,146 | 2.8 bn |
| `greenwald-epv-sp100` | equities | quarterly | 11.2 m | 37.0 m |
| `gross-profitability-sp100` | equities | quarterly | 31.3 m | 287.0 m |
| `insider-open-market-buyers` | equities | weekly | 41.2 m | 430.6 m |
| `macro-cues` | equities | monthly | 560,073 | 2.8 bn |
| `pead-sp100-sue` | equities | daily | 7.5 m | 249.9 m |
| `pre-fomc-drift-hourly` | equities | hourly | 6.6 m | 219.5 m |
| `sp100-attention` | equities | weekly | 48.2 m | 239.0 m |
| `sp100-momentum-12-1` | equities | monthly | 23.4 m | 286.3 m |
| `spin-offs` | equities | monthly | – | 711,906 |
| `spin-offs-capped-2y` | equities | monthly | – | 481,903 |
| `us-intl-dual-momentum-daily` | equities | daily | 2.2 m | 112.5 m |
| `volatility-managed-spy` | equities | monthly | 342,082 | 2.8 bn |
| `es-vol-target` | futures | daily | 824.9 m | 37.0 bn |
| `futures-risk-parity-commodities` | futures | weekly | – | 235.2 m |
| `etf-momentum` | mixed | monthly | 573,604 | 216.7 m |
| `gold-dollar-trend-long-dollar` | mixed | weekly | – | – |
