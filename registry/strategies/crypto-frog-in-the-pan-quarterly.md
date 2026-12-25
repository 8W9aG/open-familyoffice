# Quarterly frog in the pan: the 12-1 month crypto winners whose gains came most smoothly

Draw `draw-1214071205`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Among 14 Coinbase coins, the 12-1 month winners whose gains came in the most small daily steps beat the average coin over the next quarter.
- **Rule:** At the start of each quarter, hold in equal shares the four coins with a positive 12-1 month return and the most up days less down days, else bills.
- **Result:** Sharpe +0.48 against the quarterly 1/N's +0.75 from 2016 to 2026, with a drawdown of 85% against 93%; rejected.

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, the coins that rose over the last 12 months less the last month, and that rose in many small daily steps, earn more over the next quarter than the average coin. So a book that holds, each quarter, the four smoothest of these winners beats 1/N of the listed coins after costs.

## The mechanism

Da, Gurun and Warachka's "frog in the pan" says that investors pay little attention to news that comes in small, continuous steps, and much attention to news that comes in a few large jumps. A coin that rose in many small steps has underreacted, so its price keeps moving after the formation window. A coin that rose in a few large jumps was noticed at once, and its price is already fair or too high. The ones who lose are the holders who sell the smooth winners too early, because no single day told them that the coin had changed.

Crypto adds one reason. Its buyers are mostly retail traders, who watch the largest daily moves. A gain spread over many quiet days is the kind that they miss.

This unit knows these facts from before its test, all from the same 14 coins or from the same rule:

- Quarterly reversal (`crypto-reversal-quarterly`) and "beat bitcoin" quarterly momentum (`crypto-beat-bitcoin-quarterly`) are each a candidate with a Sharpe ratio below 1/N's. So a quarter's raw past return did not rank these coins well in either direction.
- Three-week cross-sectional momentum (`crypto-momentum-cross-section-3w`) was rejected.
- The same smoothness rule on five commodity funds (`commodity-etf-frog-in-the-pan`) was rejected.

This test asks whether the smoothness of the gain, not its size, ranks the winners. The universe is the siblings' universe, fixed before any return of this rule was read.

## The sources

- **Main source:** Zhi Da, Umit G. Gurun and Mitch Warachka, "Frog in the pan: continuous information and momentum", *Review of Financial Studies* 27(7), 2014. This thesis reads it through `docs/literature/quantitative-momentum.md` (Gray and Vogel, *Quantitative Momentum*, 2016), which gives its measure: FIP = sign(past return) × (% negative days − % positive days) over the 12-1 month window, and keeps the half of the momentum winners with the lowest FIP. The sample end (2007) and the publication date (2014-02-05) are the ones that `commodity-etf-frog-in-the-pan` gives for the same paper. The run is unattended, so the paper itself was not read again.
- **The quarterly rebalance** follows *Quantitative Momentum*'s final system (chapter 8), which rebalances each quarter.
- **What this rule changes.** The paper sorts US stocks. This rule uses 14 coins and keeps the four smoothest winners, not the smoothest half of the top decile. So it tests the paper's sign in another market, and isn't a replication.

## What the dependency graph says

The graph's latest build has BTC-USD, ETH-USD and BITO among its members, and no other coin. No ticker report in `docs/tickers/` covers a coin, and `registry/graphs/suggested-edges.json` has no edge onto a coin. So the graph has nothing to say about a ranking of these 14 coins. The thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** `crypto-reversal-quarterly`'s 14 coins: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP (904 days of frozen prices in 2021 to 2023). They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT.
- **Window:** the 12 months less the last month. Coins trade each day, so the window is 335 daily bars that end 30 bars before the rebalance (`formation: 335`, `skip: 30`).
- **Filter:** keep a coin only when its return over that window is above zero.
- **Signal:** the share of up days less the share of down days in that window. This is −FIP for a winner, so the smoothest winner ranks first.
- **Book:** at the start of each quarter, hold the four kept coins with the highest signal, in equal shares, each capped at a quarter of the book, long only. When fewer than four coins are kept, each empty share stays in three-month Treasury bills. Four of 14 is the cut of the siblings.
- **No short leg.** A regulated venue doesn't lend most of these coins.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins.
- One window, one skip and one count are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs, with a mean excess over 1/N above zero, and a mean excess above zero after 2007, the source's sample end.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a mean excess at or below zero.

## The result

The test: `scripts/backtest.py crypto-frog-in-the-pan-quarterly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-10-02 to 2026-12-13 (3,725 periods). The run starts when the first coins have 365 bars. Each coin enters the ranking at its 365th bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +10.6% | +32.0% | +17.8% |
| Sharpe ratio | +0.48 | +0.75 | +0.61 |
| Largest drawdown | 85% | 93% | 94% |

**The verdict is rejected, and the test refuted the thesis.** The verdict reads the harder benchmark, 1/N reset each quarter. The rule's Sharpe ratio is below 1/N's, and its mean excess over 1/N after costs and tax is −0.078% a period. The DSR is 0.937 over one trial, under the level of 0.95. StepM doesn't reject a zero alpha at a family-wise error of 10%.

- **The smooth winners lagged the average coin.** While in the market, the book earned +0.092% a day against the benchmark's +0.156%. The difference is −0.062% a day, with a standard error of 0.043%. The difference between the two Sharpe ratios in the market is −0.0100 a day, with a standard error of 0.0096. So the shortfall is about one standard error from zero: the data don't show that smoothness hurts, but they show no gain from it.
- **The filter kept the book out of most falls, and out of most rises too.** The book was in the market 85% of the days, with a mean gross exposure of 65%. Its drawdown of 85% is smaller than 1/N's 93%, but its return a year is a third of 1/N's. After each crash, no coin had a positive 12-1 month return, so the book held only bills: from 2019-01-02 to 2019-07-01, while 1/N rose 94%, and from 2022-07-02 to 2023-07-01, while it rose 19%.
- **After the source.** The source's sample ends in 2007, before the first coin, so the whole run is after the source. The `after the source` check gives a Sharpe ratio of +0.52 against the benchmark's +0.79, with a mean excess of −0.084% a period. The edge didn't hold after the source.
- **Beta.** Its beta to BTC-USD is 0.90: 0.96 in falls and 0.82 in rises. Its mean excess over BTC-USD is −0.097% a period. So the book took more of bitcoin's falls than of its rises.
- **Where this leaves the family of sibling rules.** On these 14 coins, quarterly reversal, "beat bitcoin" momentum, and now smooth 12-1 month momentum all failed to beat 1/N. Only low skewness (`crypto-low-skewness-quarterly`) beat it, by less than two standard errors. A quarter's past path doesn't rank these coins well.

## What it did without

- **The paper's full text.** The run was unattended, so the rule takes the measure from `docs/literature/quantitative-momentum.md`, and the paper's dates from `commodity-etf-frog-in-the-pan`. Issue #2567 will review the paper.
- **A wide universe.** The source keeps the smoothest half of the top momentum decile of US stocks. This rule ranks at most 14 coins, and keeps every winner before it ranks on smoothness. So the size of the gain doesn't enter the rule. Four of 14 is a coarse cut, and one coin's crash moves a quarter's book.
- **Market values.** The rule can't keep to large coins, or weight by market value, without them (`wanted`).
- **XRP**, left out for its frozen prices in 2021 to 2023.

## Literature issues opened

None. Issue #2567 already covers Da, Gurun and Warachka (2014), and `docs/literature/quantitative-momentum.md` covers Gray and Vogel (2016).
