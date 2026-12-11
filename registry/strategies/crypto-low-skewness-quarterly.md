# Quarterly low skewness: the four coins with the least lottery-like returns

Draw `draw-1211165453`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, the coins whose daily returns had the lowest skewness over the last quarter earn more over the next quarter than the average coin. So a book that holds the four coins of lowest 91-day skewness, each quarter, beats 1/N of the listed coins after costs.

## The mechanism

A coin with a right-skewed return is a lottery ticket: a small chance of a very large rise. Buyers who like lottery tickets pay too much for such coins, so their later returns are low. The coins with the least right skew are left to the buyers who want only the mean, and they earn more. The ones who lose are the buyers who pay for a chance of a jump that the price already holds. Crypto's buyers are mostly retail traders, who are the most likely to like lottery tickets.

This unit knows one fact from before its test. Quarterly reversal in the same universe (`crypto-reversal-quarterly`) was refuted: its losers did worse than 1/N after 2020. A coin's skewness and its past return are different measures, but a coin that fell slowly and then jumped can have both a high skew and a low return. The universe is that unit's, fixed before any return of this rule was read.

## The sources

- **Main source:** Yuecheng Jia, Yuzheng Liu and Shu Yan, "Higher moments, extreme returns, and cross-section of cryptocurrency returns", *Finance Research Letters* 39, 2021, article 101536 (doi:10.1016/j.frl.2020.101536). Its abstract states that it "examines the cross–sectional return predictability of the higher moments of 84 cryptocurrencies computed using intraday data", and that "the return predictability of skewness is negative". It also finds that volatility and kurtosis predict returns with a positive sign, and that extreme positive returns drive the result. Crossref finds no retraction or correction.
- **Its dates.** The journal's print issue is March 2021, so the spec gives `published: 2021`, which the harness reads as 2021-12-31. That date is later than the true date, so it makes the period after the source shorter, not longer. The abstract states no sample end, and the full text could not be read (ScienceDirect refused an automated read), so no sample end is given.
- **What wasn't read.** Without the full text, the paper's window for each moment, its holding period and the size of its long-short return are unknown. The paper measures skewness from intraday returns. This rule measures it from daily returns over a quarter. So this is a test of the paper's sign at another horizon, not a replication.

## What the dependency graph says

The graph's latest build has BTC-USD, ETH-USD and BITO among its members, and no other coin. No ticker report in `docs/tickers/` covers a coin, and `registry/graphs/suggested-edges.json` has no edge onto a coin. So the graph has nothing to say about a ranking of these 14 coins. The thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** `crypto-reversal-quarterly`'s 14 coins: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP (904 days of frozen prices in 2021 to 2023). They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT.
- **Signal:** the skewness of each coin's 91 daily simple returns before the rebalance (`skewness(price, 91)`), negated, so the coin of lowest skew ranks first.
- **Book:** at the start of each quarter, hold the four coins with the highest signal, in equal shares, long only. Four of 14 is the cut of `crypto-reversal-quarterly`, so that the two units differ only in their signal. Until more than four coins trade, the book holds every listed coin.
- **No short leg.** A regulated venue doesn't lend most of these coins.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins.
- One window and one count are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs, with a mean excess over 1/N above zero, and a mean excess above zero after 2021, the source's date.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a mean excess at or below zero.
