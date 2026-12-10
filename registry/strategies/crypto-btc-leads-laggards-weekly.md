# Bitcoin leads the other coins: hold the laggards after a week in which bitcoin rose

Draw `draw-1210052739`: strategies, explore, crypto, weekly. The draw suggested the coins no strategy uses yet, such as LTC-USD and DASH-USD, from `coinbase-exchange`. This unit trades 13 Coinbase coins other than bitcoin, and reads bitcoin.

## The claim

In a week when bitcoin rose, the Coinbase coins that rose less than bitcoin catch up in the next week. So a book that holds those laggards, and bills otherwise, beats 1/N of the same coins.

## The mechanism

News about the whole crypto market moves bitcoin first. Bitcoin has the deepest market, the most attention and most of the informed flow. A smaller coin takes the same news into its price more slowly: fewer traders watch it, and its holders react later. This is the lead-lag that Lo and MacKinlay find in US stocks, where the returns of large stocks lead those of small stocks. When bitcoin rose and a coin did not rise as far, that coin's price has not yet taken in the news, and it should rise in the next week. The ones who lose are the holders who sell the lagging coin before it catches up, and the buyers who pay up for the coin that already moved.

## The sources

- **Main source:** Andrew W. Lo and A. Craig MacKinlay, "When are contrarian profits due to stock market overreaction?", *Review of Financial Studies* 3(2), 1990 (`docs/literature/contrarian-profits-overreaction.md`). Its data are CRSP's weekly returns from 1962 to 1987-12-31, its sample end. It was published in 1990. Its Table 3a finds that about half of a weekly contrarian strategy's profit comes from cross-effects, and that large stocks' returns last week correlate 27.6% with small stocks' returns this week, against 2.0% the other way.
- The paper is about stocks, not coins. Its whole sample ends before the first bitcoin, so this unit's whole backtest is after the source. The transfer to crypto is this thesis's own.
- `docs/literature/crypto-risk-factors.md` (Liu, Tsyvinski and Wu 2022) finds that the crypto market factor drives most coin returns, and that one-week momentum, not reversal, holds in the cross-section. That is the case against this thesis: a coin that lagged may go on lagging.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

The graph's latest build (2026-12-08) has BTC-USD, ETH-USD and BITO among its members, and no other coin. So it has no edge from bitcoin to any coin that this unit holds except ETH-USD. The thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** the 13 coins other than BTC-USD in `crypto-momentum-cross-section-3w`'s universe: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP (frozen prices in 2021 to 2023). They are ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT. EOS and REP were later delisted. The universe was fixed by that unit before any return of this rule was read.
- **Read:** BTC-USD's close, which the unit reads and doesn't trade.
- **Signal:** over the last 7 daily bars (one week), bitcoin's return less the coin's return.
- **Gate:** hold a coin only when bitcoin's 7-day return is above 0 and the coin's signal is above 0, that is, the coin rose less than bitcoin.
- **Book:** at the start of each week, hold every coin that passes the gate in equal shares, long only. With no coin past the gate, hold bills.
- **Parameters:** `lookback: 7` (the paper's one-week lag), `zero: 0`. No other value is tried.
- **Benchmark:** 1/N of the 13 coins, as listed.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs. The book is out of the market in the weeks after bitcoin fell, so its drawdown should also be smaller.
- **Refuted:** a Sharpe ratio at or below 1/N's. A gross edge that costs remove refutes it after costs too. If the book beats 1/N only by being out of the market after bitcoin's falls, and not by the laggards' catch-up, that is a weak support at best; the write-up says which it is from the result's numbers.
