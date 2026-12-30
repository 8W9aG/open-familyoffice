# Bitcoin leads the other coins: hold the laggards after a week in which bitcoin rose

Draw `draw-1210052739`: strategies, explore, crypto, weekly. The draw suggested the coins no strategy uses yet, such as LTC-USD and DASH-USD, from `coinbase-exchange`. This unit trades 13 Coinbase coins other than bitcoin, and reads bitcoin.

## In brief

- **Claim:** In a week when bitcoin rose, the Coinbase coins that rose less than bitcoin catch up in the next week (Lo and MacKinlay's lead-lag).
- **Rule:** At the start of each week, hold in equal shares each of 13 coins whose 7-day return was below bitcoin's, only when bitcoin's was above 0, else bills.
- **Result:** Sharpe -0.52 against the 13 coins' buy and hold +0.67 from 2016 to 2026, with a drawdown of 100.0% against 95%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-btc-leads-laggards-weekly`, on Coinbase Exchange's daily bars from 2016-05-31, ETH-USD's first bar, to 2026-12-09 (3,845 periods). Each coin enters on its first bar, and EOS-USD and REP-USD leave at their last. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | The 13 coins bought and held | 1/N of the 13 coins |
| --- | --- | --- | --- |
| A year | −39.9% | +55.7% | +13.4% |
| Sharpe ratio | −0.44 | +0.91 | +0.57 |
| Largest drawdown | 99.9% | 94.0% | 95.1% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.086 over 1 trial, against the level of 0.95. Its mean excess over the benchmark after costs and tax is −0.32% a period. The verdict reads buy and hold, which holds ETH-USD alone until the other coins list.

**The thesis didn't hold.** The book lost 99.5% of its capital.

- **After the source.** The source's sample ends on 1987-12-31, so all 3,845 periods are after it. The Sharpe ratio after it is −0.40 against the benchmark's +0.94.
- **In the market.** The book held coins in 52% of the periods (1,985). In those periods its mean return was −0.044% a day against the benchmark's +0.35%. So the laggards it held did worse than the coins as a whole in the same weeks. They didn't catch up. This agrees with Liu, Tsyvinski and Wu's one-week momentum, and not with the lead-lag.
- **Costs.** The book turns over 10.4% of itself a day, as the set of laggards changes each week. The trading-speed check finds that costs take 167% of its Sharpe ratio before costs. So before costs the Sharpe ratio was about +0.65: a little above 1/N's +0.57, but below buy and hold's +0.91, with half the time out of the market. Some of that gross return comes from being out of the market after bitcoin's falls, not from the catch-up, as the in-market return shows. Costs then turn it into a large loss.
- **The lead-lag in stocks may not carry over.** In Lo and MacKinlay's data, a small stock's lag is partly stale prices: it doesn't trade every day. Coins trade every hour of every day on many venues, so a coin's price is never stale for a week. A coin that rose less than bitcoin did so at prices that traded, and in this sample it went on doing less well.

## What it did without

- **Market values.** The paper's lead-lag runs from large to small stocks. This rule can't measure size, so it treats every coin other than bitcoin as small. ETH-USD is not small.
- **A short leg.** Lo and MacKinlay's portfolio is long-short and weights by the deviation from the mean. A regulated venue doesn't lend most of these coins, so this is long only, in equal shares.
- **A wider cross-section.** Coinbase listed 15 coins by 2019, and few before 2018. So in 2016 and 2017 the book chose from one to four coins.
- **Quoted spreads.** The coins' spreads are the harness's estimates, not quotes. With 10% turnover a day, the result depends on them.

## Literature issues opened

None. The main source has its page, `docs/literature/contrarian-profits-overreaction.md`, and so has `docs/literature/crypto-risk-factors.md`. No other source was read.

## Note, 2026-12-30: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held up to 147% of its capital. Now the purchase waits for the sale (#4243). The reruns of #4271 missed this record, and #4883 found it. The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −0.523 to −0.516, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
