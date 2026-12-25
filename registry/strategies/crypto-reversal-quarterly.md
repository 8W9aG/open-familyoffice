# Quarterly reversal: the four coins that fell most over the last quarter

Draw `draw-1211053146`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Among 14 Coinbase coins, the four that fell most over the last quarter beat the average coin over the next quarter (Dobrynskaya).
- **Rule:** At the start of each quarter, hold in equal shares the four coins with the lowest 91-day return, long only.
- **Result:** Sharpe +0.65 against the quarterly 1/N's +0.71 from 2016 to 2026, with a drawdown of 95% against 93%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-reversal-quarterly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-01-02 to 2026-12-10 (3,996 periods). Each coin enters on its first bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +23.7% | +30.8% | +17.6% |
| Sharpe ratio | +0.65 | +0.71 | +0.58 |
| Largest drawdown | 95% | 93% | 93% |

**The verdict is candidate, but the thesis didn't hold.** The verdict reads the harder benchmark, 1/N reset each quarter. The DSR is 0.985 over one trial, against the level of 0.95, so the label is candidate. That DSR is over the bills: it measures the coins' own return, not an edge. The mean excess over the benchmark after costs and tax is −0.0043% a period, below zero, and StepM doesn't reject a zero alpha. So it isn't a paper trade. By the test that this thesis set before the run, a Sharpe ratio at or below 1/N's and a mean excess at or below zero, the claim is refuted. It beats only 1/N reset each day, which isn't the benchmark that the thesis named.

- **Before and after the source.** Up to the source's sample end, 2020-12-31, the Sharpe ratio was +1.20 against the benchmark's +1.17 (1,826 periods), with a mean excess of +0.005% a period. After it, the Sharpe ratio was +0.23 against +0.31 (2,170 periods), with a mean excess of −0.011% a period. So the small edge in the paper's years didn't hold after them.
- **Beta.** Its beta to the benchmark is 1.00, and its beta to BTC-USD is 1.11, 1.24 in falls. The book is the coin market, with more of its falls.
- **Costs.** It turns over 1.3% of itself a day. Costs take 12% of its Sharpe ratio before costs, within Carver's limit of a third. So costs don't explain the miss.
- **The losers that died.** The universe keeps delisted coins (EOS, REP) and OXT, which fell close to zero. A rule that buys the quarter's worst coins buys these coins on their way down, which a survivor-only universe would hide.

## What it did without

- **The paper's full text.** SSRN refused an automated read, so the rule takes only the abstract's horizon and its claim about losers. The paper's sorts, its count of portfolios and its size filter weren't read.
- **A wide universe.** The paper ranks 2,000 coins; this unit ranks 14 at most, and fewer than five before October 2018. Four of 14 is a coarse cut, and one coin's crash moves a quarter's book.
- **Market values.** The rule can't keep to large coins, or weight by market value, without them (`wanted`).
- **XRP**, left out for its frozen prices in 2021 to 2023.

## Literature issues opened

- #2655: review Dobrynskaya (2023), *Cryptocurrency momentum and reversal*.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio stays at +0.64, and the largest drawdown stays at 95.4%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
