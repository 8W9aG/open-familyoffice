# Cross-sectional three-week momentum among the coins Coinbase listed by 2019

## What failed in `crypto-momentum`

`crypto-momentum` took Liu, Tsyvinski and Wu's crypto momentum and could not run it. The paper ranks a cross-section of coins each week and holds the winners. With only BTC-USD and ETH-USD registered, the parent judged each coin on the sign of its own 7-day return, a time-series rule that the paper doesn't test. It was rejected: a Sharpe ratio of +0.09 on Coinbase's prices against 1/N's +0.93, with a drawdown of 98%.

Its eight revisions kept the two coins and made the time-series signal slower (90 and 180 days), smoother or volatility-targeted. None of them tested the paper's claim, which is about the cross-section. Coinbase Exchange keeps its delisted coins (#663, #935), so a cross-section with no survivor screen can now be built. This revision tests the paper's rule itself: rank the coins, and hold the top.

## The claim

Among the coins that Coinbase listed against the US dollar by the end of 2019, the coins with the highest return over the last three weeks earn more over the next week than the average coin. So a book that holds the top four each week beats 1/N of the listed coins.

## The mechanism

Liu, Tsyvinski and Wu read the momentum as investor underreaction or slow attention to news about a coin. A coin's buyers in crypto are mostly retail, and news spreads over days through social media. So a coin's rise is followed by more rise, as late buyers arrive. The ones who lose are those late buyers, and holders who sell a rising coin too early.

## The sources

- **Main source:** Yukun Liu, Aleh Tsyvinski and Xi Wu, "Common risk factors in cryptocurrency", NBER working paper w25882, May 2019; *Journal of Finance* 77(2), 2022 (`docs/literature/crypto-risk-factors.md`). Its sample is 2014 to 2018, so its sample end is 2018 and it was published in 2019. Its momentum factor, CMOM, is long the top 30% of coins by three-week return and short the bottom 30%, rebalanced weekly. Three-week momentum gave a long-short return of 4.1% a week (t = 2.74), before costs. Momentum held only among the coins above the median size: 4.2% a week, against 0.6% below it.
- The authors chose three weeks because it gave the largest spread of the four lookbacks they tried. This revision takes three weeks from the paper and tries no other.

## The exact rule

- **Universe:** each Coinbase Exchange `*-USD` product, delisted ones too, that had a daily candle with volume in the 300 days to 2019-12-31, less stablecoins and wrapped or staked coins. The screen is `scripts/fil_overnight_data.py`'s, with the end set to 2019-12-31. It found 15 coins: ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XRP, XTZ and ZRX. EOS and REP were later delisted, and their bars end at their last trade.
- **XRP is left out.** Coinbase suspended its trading from January 2021 to July 2023, and its candles in that time are 904 days with no volume at a frozen price. A frozen price has a return of zero, so the ranking could buy a coin that can't be bought. The grammar can't read a coin's own volume, so the universe is the other 14 coins. This was decided from the data's volume, before any return was read.
- **Signal:** each coin's return over the last 21 daily bars (three weeks).
- **Book:** at the start of each ISO week, hold the four coins with the highest signal, in equal shares, long only. Four is 30% of 14, the paper's CMOM cut. A coin is ranked only from its first bar. Until more than four coins trade (October 2018), the book holds every listed coin.
- **No short leg.** The short side of most coins can't be had on a regulated venue, and the literature page finds the long side among large coins the version most likely to survive costs.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the 14 coins, as listed.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's, after costs, from late 2018 when the ranking starts to choose. The edge should hold after 2018, the source's sample end.
- **Refuted:** a Sharpe ratio at or below 1/N's, or an edge that is there only up to 2018 and gone after. The book turns over much of itself each week, so costs could also eat a gross edge. That would refute the claim after costs.
- The family now has 10 trials, so a candidate verdict needs a deflated Sharpe ratio of 0.95 over all 10.
