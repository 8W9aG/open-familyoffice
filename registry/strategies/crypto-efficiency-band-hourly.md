# Crypto efficiency trend with an exit band, hourly

Draw `draw-1212075122`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-efficiency-trend-hourly`, so it is a new trial in that family. This thesis was written before any test.

## What failed in the unit that it revises

`crypto-efficiency-trend-hourly` held each of `BTC-USD` and `ETH-USD` in a half sleeve while its 504-hour return was above 0 and its 504-hour Kaufman efficiency ratio was above 0.07. It was rejected: net Sharpe −0.89 against 1/N's +0.85. Its write-up found two causes:

1. **Chatter at the line.** The rule entered and exited at the same line, `ER = 0.07`. So it made 1,111 round trips with a median hold of 4 hours. The mean gross gain of a trade (+1.00% on `BTC-USD`, +1.08% on `ETH-USD`) was less than the 1.80% round-trip taker fee of `coinbase-advanced-us`. Costs took 171% of the gross Sharpe.
2. **The filter dropped good hours.** Uptrends with `ER <= 0.07` still earned a conditional gross Sharpe of about +1.2 in both coins. The hard filter lost them.

The write-up asked for hysteresis. This revision gives it.

## The claim

A position that opens only on a clean uptrend and closes only when the trend turns down makes far fewer trades than the same filter used at one line. Each trade then lasts long enough for its gross gain to pay the fee. So the gross trend signal on hourly Bitcoin and Ether survives Coinbase's fees, and the net Sharpe beats 1/N's.

## The mechanism

- **Why the trend earns.** Crypto has no cash flows to anchor its value, so investors learn from past prices and from flows, and returns trend over one to four weeks (Liu, Tsyvinski and Wu, 2022; Detzel et al., 2021). The unit that this revises measured it: on the same bars, an uptrend of 504 hours earned a gross Sharpe of +1.36 on `BTC-USD` and +0.98 on `ETH-USD`, and a downtrend earned about 0.
- **Why the band cuts trades.** Kaufman's efficiency ratio is high when the price moves in one direction and low when noise dominates (Kaufman, 2019). Here it decides only the entry. After the entry, the position stays through noisy uptrend hours, which the earlier test found still pay. It closes only when the 504-hour return is at or below 0. To enter again, the signed ratio must go from 0 or below to above 0.07. A random wander about one line can't do that each hour.
- **Why less trading pays more net.** Gârleanu and Pedersen (2013) show that with trading costs, a trader must give less weight to fast signals and trade less often than the signal changes. A no-trade band is the form of that result for a cost that is a fixed share of each trade.
- **Who loses.** Short-term traders who buy and sell each hourly cross of a trend line, and holders who sit through crypto's falls of 70% to 90%.

## The sources

- **Kaufman, P. J. (2019).** *Trading Systems and Methods*, Sixth Edition, John Wiley & Sons, Chapter 1 (`docs/literature/kaufman-trading-systems.md`, #506). This is the main source. It was published in 2019, and the open excerpt states no sample end. So the spec records `published: 2019` and no `sample_end`, as the unit that this revises did.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs. *The Journal of Finance* 68(6), 2309–2340 (`docs/literature/dynamic-trading-transaction-costs.md`, #632).
- **Liu, Y., Tsyvinski, A. and Wu, X. (2022).** Common risk factors in cryptocurrency. *The Journal of Finance* 77(2), 1133–1172 (`docs/literature/crypto-risk-factors.md`).
- **Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021).** Learning and predictability via technical analysis: evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137 (#1064).
- **The rejected unit's own write-up** (`registry/strategies/crypto-efficiency-trend-hourly.md`). Its decomposition of gross returns is a result found on the same data before this test. So the idea carries hindsight, and it is counted as a trial in the same family.

## What the dependency graph says

Neither `BTC-USD` nor `ETH-USD` has a research report in `docs/tickers/`, so no section 4 gives the series that predict them. The rule reads only each coin's own price. It uses no edge of the dependency graph, and it neither agrees nor disagrees with one.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, hourly bars from Coinbase Exchange, with `coinbase-advanced-us` fees and the range-estimated spread (#1175).
- **Signed efficiency:** the 504-hour efficiency ratio with the sign of the 504-hour return, `ratio(efficiency(price, window), difference(gt(return(price, window), $zero), lt(return(price, window), $zero)))`. The divisor is +1 in an uptrend and −1 in a downtrend, so the ratio is the efficiency times that sign. It runs from −1 to +1.
- **The band:** `band(signed efficiency, open, close, hold)`, with `open: 0.07`, `close: 0` and `hold: 504`.
  - A coin opens long when its signed efficiency is above 0.07, the same line as in the unit that this revises (about 1.57 times the random-walk value 1/√504).
  - It stays long until its signed efficiency is at or below 0, which is when its 504-hour return is at or below 0.
  - `hold: 504` is how far back the band reads for the last opening. A position also closes when no hour of the last 504 had a signed efficiency above 0.07. So a trend that has not been clean for three weeks is dropped. 504 is the window of the signal, so it adds no new number.
- **When:** `band(...) > $zero`. The band's short side is not traded.
- **Sizing:** `weights: equal`, `side: long`, `cap: half`. Each coin has its own 50% sleeve. The rest earns three-month bills (`DTB3`).
- **Benchmark:** 1/N of the two coins, held long.
- **Parameters:** `window: 504`, `zero: 0`, `open: 0.07`, `close: 0`, `hold: 504`, `half: 0.5`. None were tuned on the data.

## The result expected, and what refutes it

**Expected:** far fewer round trips than the 1,111 of the unit that this revises, a median hold of days, not hours, and a mean gross gain a trade above the fee and spread. The net Sharpe should be above 1/N's over the whole sample and after 2019, with a smaller drawdown than 1/N's.

**Refuted if any of these is true:**

- The net Sharpe is not above 1/N's, or the deflated Sharpe ratio, StepM or the after-the-source check fails.
- Costs still take more than one third of the gross Sharpe (the trading-speed check fails).
- The band does not cut the count of trades well below that of the unit that this revises.
