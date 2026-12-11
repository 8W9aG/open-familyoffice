# Quarterly reversal: the four coins that fell most over the last quarter

Draw `draw-1211053146`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, the coins with the lowest return over the last quarter earn more over the next quarter than the average coin. So a book that holds the four worst coins of the last 91 days, each quarter, beats 1/N of the listed coins after costs.

## The mechanism

Dobrynskaya finds that crypto's cross-sectional momentum lasts only two to four weeks. Over longer horizons it reverses, and the losers drive the reversal. The likely reason is overreaction: retail buyers chase a coin's news and its rise, then sell it too hard in the fall that follows. The ones who lose are the holders who sell a coin at the bottom of a long fall, and the late buyers of a coin at its peak.

This unit knows one fact from before its test. Three-week momentum in the same universe (`crypto-momentum-cross-section-3w`) was rejected, and its write-up guessed that a small coin's rise reverses. That is a guess about weeks, not quarters, and it was not tested. The horizon and the source here are other ones. The universe is that unit's, fixed before any return of this rule was read.

## The sources

- **Main source:** Victoria Dobrynskaya, "Cryptocurrency Momentum and Reversal", *The Journal of Alternative Investments* 26(1), 2023, pp. 65–76 (doi:10.3905/jai.2023.1.189; SSRN 3913263). Its abstract states "a sample of 2,000 biggest cryptocurrencies during 2014-2020", "a significant reversal on longer horizons beyond 1 month", and "The main drivers of the reversal effect are 'past loser' cryptocurrencies." It sorts and holds for one week up to two years. Its sample end is 2020, as the abstract states it, and it was published in 2023, the journal's issue year. The SSRN posting date wasn't read, so it isn't given.
- SSRN refused an automated read, and no open copy of the full text was found. So the paper's exact sorts, its portfolio count and the size of the long-short return weren't read. The rule below takes only the abstract's horizon and its claim about losers.

## What the dependency graph says

The graph's latest build (2026-12-08) has BTC-USD, ETH-USD and BITO among its members, and no other coin. No ticker report in `docs/tickers/` covers a coin. So the graph has nothing to say about a ranking of these 14 coins. The thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** `crypto-momentum-cross-section-3w`'s 14 coins: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP (904 days of frozen prices in 2021 to 2023). They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT. EOS and REP were later delisted.
- **Signal:** each coin's return over the last 91 daily bars (one quarter; the coins trade every day), negated, so the coin that fell most ranks first.
- **Book:** at the start of each quarter, hold the four coins with the highest signal, in equal shares, long only. Four is about 30% of 14, the cut of `crypto-momentum-cross-section-3w`, chosen so that the two units differ only in horizon and sign. Until more than four coins trade, the book holds every listed coin.
- **No short leg.** A regulated venue doesn't lend most of these coins.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins.
- One lookback and one count are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs, with a mean excess over 1/N above zero, from late 2018 when the ranking starts to choose, and still after 2020, the source's sample end.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a mean excess at or below zero. The losers in this universe include coins that later died (REP, OXT, EOS). A survivor-free universe of losers can keep losing, and that would refute the claim here too.
