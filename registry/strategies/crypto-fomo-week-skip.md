# Altcoins held each week, less the ones after an abnormal rise

## In brief

- **Claim:** An altcoin that has just had an abnormally large weekly rise does worse than the other altcoins in the next week.
- **Rule:** Each week, hold 12 Coinbase altcoins in equal shares, less each coin whose 7-day return is over 2 standard deviations above its last year's, else bills.
- **Result:** Sharpe +0.31 against the 12 coins' buy and hold +0.30 from 2017 to 2026, with a drawdown of 95% against 96%; rejected.

## The claim

In the smaller Coinbase coins, a week with an abnormally large rise is followed by a weak week. So a book that holds 12 altcoins in equal shares each week, but leaves out each coin whose last 7-day return is more than 2 standard deviations above its normal, beats 1/N of the same 12 coins.

## The mechanism

Baur and Dimpfl (2018) find that in most of the 20 largest coins, a gain raises the next day's volatility by more than a loss does, the opposite of the leverage effect in stocks. They read it as uninformed traders who buy into rises ("fear of missing out", pump and dump schemes), and informed traders who act against them. If that reading is right, a coin that has just had an abnormal rise was bought by late, uninformed buyers at a price above its value. The price then falls back as the buying stops and informed holders sell into it. The ones who lose are the late buyers of the coin that has already moved. The ones who gain, here, are the holders who stand aside for a week.

## The sources

- **Main source:** Dirk G. Baur and Thomas Dimpfl, "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, December 2018, pp. 148–151 (`docs/literature/asymmetric-volatility-cryptocurrencies.md`). Its data end on 8 August 2018, its sample end. It was published in December 2018; the journal accepted it on 4 October 2018. The spec gives both dates, `sample_end: 2018-08-08` and `published: 2018-10-04` (the acceptance, the first date it was public); the harness splits at the sample end.
- The paper measures volatility, not returns. It tests no trading rule, and only 2 of its 20 coins have a significant asymmetry at 5%. The step from "gains raise volatility" to "gains reverse" is this thesis's own, from the paper's own reading of who trades.
- The paper exempts Bitcoin and Ether: in them it finds "only weak evidence". So the universe leaves out both.
- The case against: Liu, Tsyvinski and Wu (2022, `docs/literature/crypto-risk-factors.md`) find that one-week and three-week momentum, not reversal, hold in the cross-section of coins. A coin that rose a lot may go on rising. `crypto-btc-leads-laggards-weekly` found the same in these coins: the laggards went on lagging.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

The graph's latest build has BTC-USD, ETH-USD and BITO among its members, and no other coin, and `docs/tickers/` has no report on any coin that this unit holds. So the graph has no edge into any of the 12 coins. The thesis uses no edge, and sets no `edges`.

## The exact rule

- **Universe:** the 12 coins of `crypto-momentum-cross-section-3w`'s universe other than BTC-USD and ETH-USD: LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT, all `*-USD` on Coinbase Exchange. That universe was fixed before any return of this rule was read; it leaves XRP out for its frozen prices in 2021 to 2023. EOS and REP were later delisted, and leave at their last bar.
- **Signal:** the coin's 7-day return as a z-score against its last 365 daily readings of the 7-day return.
- **Gate:** hold a coin only when that z-score is at or below 2.
- **Book:** at the start of each week, hold every coin that passes the gate in equal shares, long only. With no coin past the gate, hold bills.
- **Parameters:** `lookback: 7` (one week), `year: 365`, `entry: 2`. No other value is tried.
- **Benchmark:** 1/N of the 12 coins.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs, with a mean return in the weeks a coin is left out below the coins' mean in those weeks.
- **Refuted:** a Sharpe ratio at or below 1/N's. A gross edge that costs remove refutes it after costs too. The book holds nearly all the coins nearly all the time, so its result will be close to 1/N's either way; a small gap in either direction is no evidence.

## The result

The test: `scripts/backtest.py crypto-fomo-week-skip`, on Coinbase Exchange's daily bars from 2017-08-29, when LTC-USD first has a year of 7-day returns to read, to 2026-12-11 (3,392 periods). Each coin enters when its z-score first has a value, and EOS-USD and REP-USD leave at their last bar. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | The 12 coins bought and held | 1/N of the 12 coins |
| --- | --- | --- | --- |
| A year | −10.7% | −10.7% | −18.4% |
| Sharpe ratio | +0.31 | +0.30 | +0.21 |
| Largest drawdown | 94.9% | 96.4% | 97.5% |

**The verdict is rejected.** The deflated Sharpe ratio is 0.830 over 1 trial, against the level of 0.95, and StepM does not reject a zero alpha. The verdict reads buy and hold, which holds LTC-USD alone until the other coins list.

**By its own test the thesis is not refuted, but it has no support.** The thesis named 1/N's Sharpe ratio as the bar, and the book's +0.31 is above 1/N's +0.21. That gap is not the rule's work. Buy and hold of the same coins, which the verdict reads, has +0.30, so the gap is between two ways of weighting the coins, not between holding and skipping the coins after a rise. The thesis should have named the verdict's benchmark. The book is the benchmark with a few coin-weeks left out, as the thesis expected: it was in the market in 99.4% of the periods, with a mean gross exposure of 0.99 and a beta of 0.98 to the benchmark. So the test is whether the coin-weeks it left out did worse than the rest, and they didn't, by any margin that can be told from noise:

- **In the market.** Its mean return in the market was +0.079% a day against the benchmark's +0.090% in the same periods, an excess of −0.011% with a standard error of 0.021%. Against random books with the same exposure it ranks at the 88th percentile (p = 0.126).
- **After the source.** The harness splits at the source's sample end, 2018-08-08. Before it, in 345 periods, the Sharpe ratio was +0.77 against the benchmark's +0.56. After it, in 3,047 periods, it was +0.26 against +0.29, with a mean excess of −0.005% a period. So the small edge of the whole run comes from the first year, when the book held only LTC-USD and a few new coins, and it did not hold out of sample.
- **Costs.** The book turns over 2.2% of itself a day, as coins leave and come back. Costs and tax take a little; they don't decide the result.
- **What this says about the mechanism.** Baur and Dimpfl's asymmetry is about volatility. This test finds no sign that the rise behind it reverses in the next week. That agrees with Liu, Tsyvinski and Wu's finding of short-term momentum, not reversal, in coins, and with the weak per-coin evidence on the literature page.

## What it had to do without

- **The paper's universe.** Baur and Dimpfl use the 20 largest coins by market value. The registry has no coin market values, so the universe is the fixed set of Coinbase coins with volume in 2019, which is close to that list but not the same. It leaves out XRP, one of the paper's coins, for its frozen prices in 2021 to 2023.
- **A short cross-section at the start.** Until late 2018 only LTC-USD and a few coins had a year of data, so the first year rests on very few coins.
- **No downside scale.** The literature page suggests scaling altcoins by their downside volatility, which separates gains from losses. The grammar has no product of two nodes, so it can't build a semivariance; this unit tests the return side of the story instead.

## Literature issues

None opened. Both sources the thesis cites have pages in `docs/literature/`.
