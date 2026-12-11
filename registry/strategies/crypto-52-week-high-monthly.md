# The four of the 14 coins Coinbase listed by 2019 nearest their 52-week high, monthly

Draw `draw-1211134251`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## The claim

A coin whose price is near its 52-week high keeps beating a coin whose price is far below its own 52-week high. So, at the start of each month, hold the four coins of the 14 that are nearest their 52-week high, in equal shares and long only. This book earns more than 1/N of the listed coins.

## The mechanism

The 52-week high is an anchor. Traders who see a price near its high doubt that it can go higher, so they sell good news too early and the price under-reacts. A price far below its high under-reacts to bad news in the same way. When the news is fully priced in, the coin near its high rises further and the coin far from its high falls further (George and Hwang, 2004). Crypto has many retail traders, who are likely to use a round, visible anchor, so the effect could be stronger here than in stocks. The traders who lose to the rule sell a rise early at the anchor, and buy a coin that fell far below its old high in the hope that it returns there.

The nearness ratio also differs from plain momentum. A coin that fell 80% and then doubled has a high past return, but it is still far from its high. So the rule tests something that the registry's crypto momentum rules (`crypto-momentum-cross-section-3w`, `crypto-beat-bitcoin-quarterly`) do not.

## The sources

- George, T. J. and Hwang, C.-Y. (2004). The 52-week high and momentum investing. *Journal of Finance*, 59(5), 2145–2176. doi:10.1111/j.1540-6261.2004.00695.x. The main source, read from the authors' copy. Its tables report "average monthly portfolio returns from July 1963 through December 2001", so the sample end is **2001-12-31**. The issue is October 2004, and the paper gives no day, so the spec gives the year **2004**. Its strategy ranks stocks each month on the ratio of the current price to the highest price of the past 12 months, holds the top 30% long and the bottom 30% short in equal weights, and holds each portfolio for 6 months. The source is on US stocks, so all of the crypto sample is after it: the whole test is out of sample for the anchor idea.
- Liu, Tsyvinski and Wu (2022), *Common Risk Factors in Cryptocurrency* (`docs/literature/crypto-risk-factors.md`): crypto has a momentum factor at horizons of one to four weeks. It does not test the 52-week high.
- `commodity-etf-52-week-high`, the same anchor on five commodity ETFs, was rejected. That is one market with five assets, so it says little about crypto.

## What the dependency graph says

The graph (`registry/graphs/all.json`, built 2026-12-08) has members for Yahoo's BTC-USD and ETH-USD only, and no other coin of the 14. No ticker research report covers a coin. The rule ranks the coins against each other on their own prices, so it uses no edge of the graph.

## The exact rule

- Tickers: the 14 coins of `crypto-low-volatility-monthly`: each Coinbase Exchange coin quoted in US dollars that traded in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP. They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT.
- Horizon: monthly.
- Score: the nearness ratio, the close over the highest close of the last `lookback: 365` daily bars. Coinbase trades every day, so 365 bars are 52 weeks. In the grammar: `ratio(price, max(price, lookback))`.
- Sizing: `side: long`, `top: 4`, equal weights. Four of 14 is about the source's top 30%. The rule is long only, because a coin can't be sold short on Coinbase's spot market. Until a coin has 365 bars it isn't ranked. Until more than four coins can be ranked, it holds every coin that can.
- Holding: one month, not the source's six, because the draw is monthly.
- Benchmark: the default, 1/N of the listed coins.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's, with a smaller drawdown, because a coin far below its high, such as a coin in a long fall to delisting, is never held. A candidate verdict is possible but not likely, with 14 coins and about eight years of ranked months.

Refuted: a mean return at or below 1/N's over the whole sample.
