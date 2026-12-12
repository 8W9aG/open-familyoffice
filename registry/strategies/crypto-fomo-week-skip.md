# Altcoins held each week, less the ones after an abnormal rise

## The claim

In the smaller Coinbase coins, a week with an abnormally large rise is followed by a weak week. So a book that holds 12 altcoins in equal shares each week, but leaves out each coin whose last 7-day return is more than 2 standard deviations above its normal, beats 1/N of the same 12 coins.

## The mechanism

Baur and Dimpfl (2018) find that in most of the 20 largest coins, a gain raises the next day's volatility by more than a loss does, the opposite of the leverage effect in stocks. They read it as uninformed traders who buy into rises ("fear of missing out", pump and dump schemes), and informed traders who act against them. If that reading is right, a coin that has just had an abnormal rise was bought by late, uninformed buyers at a price above its value. The price then falls back as the buying stops and informed holders sell into it. The ones who lose are the late buyers of the coin that has already moved. The ones who gain, here, are the holders who stand aside for a week.

## The sources

- **Main source:** Dirk G. Baur and Thomas Dimpfl, "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, December 2018, pp. 148–151 (`docs/literature/asymmetric-volatility-cryptocurrencies.md`). Its data end on 8 August 2018, its sample end. It was published in December 2018; the journal accepted it on 4 October 2018. The page is dated by the acceptance, the first date it was public, so the after-source split is at 2018-10-04 with `published: 2018-10-04`.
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
