# Quarterly frog in the pan: the 12-1 month crypto winners whose gains came most smoothly

Draw `draw-1214071205`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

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
