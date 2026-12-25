# Quarterly low skewness: the four coins with the least lottery-like returns

Draw `draw-1211165453`: an explore draw for a quarterly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Among 14 Coinbase coins, the four whose daily returns were least right-skewed over the last quarter beat the average coin over the next quarter (Jia, Liu and Yan).
- **Rule:** At the start of each quarter, hold in equal shares the four coins with the lowest skewness of their last 91 daily returns, long only.
- **Result:** Sharpe +0.81 against the quarterly 1/N's +0.72 from 2016 to 2026, with a drawdown of 91% against 93%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-low-skewness-quarterly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-01-02 to 2026-12-10 (3,996 periods). Each coin enters on its first bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +41.2% | +31.6% | +18.4% |
| Sharpe ratio | +0.81 | +0.72 | +0.59 |
| Largest drawdown | 91% | 93% | 94% |

**The verdict is paper trade, and the thesis held by the test that it set.** The verdict reads the harder benchmark, 1/N reset each quarter. The DSR is 0.996 over one trial, against the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is +0.029% a period. The Sharpe ratio is above 1/N's, and the mean excess is above zero, so the claim isn't refuted.

- **The edge is small and noisy.** The mean excess in the market is +0.030% a day, with a standard error of 0.023%. The difference between the two Sharpe ratios is +0.0046 a day, with a standard error of 0.0053. So neither is two standard errors from zero. The DSR is over the bills: it measures the coins' own return as much as an edge.
- **Before and after the source.** The split is at 2021-12-31, the source's print year. Before it, the Sharpe ratio was +1.33 against the benchmark's +1.23 (2,191 periods), with a mean excess of +0.036% a period. After it, the Sharpe ratio was +0.04 against −0.08 (1,805 periods), with a mean excess of +0.022% a period. So the edge held after the source, but the coins themselves earned almost nothing.
- **Beta.** Its beta to the benchmark is 1.00, and its beta to BTC-USD is 1.05: 1.20 in falls and 0.89 in rises. The book is the coin market, with more of its falls. Its mean excess over BTC-USD is +0.009% a period.
- **Factors.** Against Fama and French's five factors and momentum, its loading on the market is 1.02 and on profitability (RMW) −0.70, with an R² of 7%. Stock factors explain little of a coin book.
- **Costs.** It turns over 1.2% of itself a day. Costs take 10% of its Sharpe ratio before costs, within Carver's limit of a third.
- **Tails.** The lower tail exponent is 2.95 ± 0.21, below 4, so errors that rest on kurtosis, such as the DSR's, may not hold.
- **Against `crypto-reversal-quarterly`.** That unit used the same universe and cut, and its losers trailed 1/N after 2020. A low-skew coin is the opposite of a lottery ticket, not a past loser, and this unit kept a small edge after the source.

## What it did without

- **The paper's full text.** ScienceDirect refused an automated read, so the rule takes only the abstract's sign. The paper's moment window, holding period and sample end weren't read.
- **Intraday returns.** The paper measures skewness from intraday data. This rule reads 91 daily returns, a noisier estimate of a coin's skew. Coinbase Exchange's hourly bars could give one, but that would be a new trial in this family.
- **A wide universe.** The paper ranks 84 coins; this unit ranks 14 at most, and fewer than five before October 2018. Four of 14 is a coarse cut, and one coin's crash moves a quarter's book.
- **Market values.** The rule can't keep to large coins, or weight by market value, without them (`wanted`).
- **XRP**, left out for its frozen prices in 2021 to 2023.

## Literature issues opened

- #2714: review Jia, Liu and Yan (2021), *Higher moments, extreme returns, and cross-section of cryptocurrency returns*.

The paper that a "paper trade" verdict needs (#1846) is issue #2715.

## Note, 2026-12-15: protocol version 12

Protocol 12 (#3123) changes only the position check of discrete event runs, so it does not change this rule. On its rerun under protocol 12, three more days of data (to 15 December) and revised returns on 3 and 4 December are enough to move StepM at 10% from a rejection to no rejection. Its Sharpe ratio after tax still beats its benchmark's, by 0.0045 a period. The verdict moves from "paper trade" to "candidate". The paper already found that the rule's edge over its benchmark is not significant.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.81 to +0.82, and the largest drawdown stays at 90.9%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
