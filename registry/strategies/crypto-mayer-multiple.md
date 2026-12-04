# BTC and ETH out of quarters that start in a bubble

Draw `draw-1204154548`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## The claim

At the start of each quarter, hold each of `BTC-USD` and `ETH-USD`, in equal shares, unless its close is 2.4 times its mean close over the last 200 daily bars or more. Hold three-month Treasury bills in place of a coin that is that far above its mean. The claim is that a coin that starts a quarter far above its 200-day mean earns less in that quarter than at other times, by enough that leaving it out beats `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry reads how far a coin is above its long mean. `crypto-trend-ma` reads a 20-day mean each day, and it holds a coin above its mean, not one below a cap.

## The mechanism

Crypto has no cash flows, so its price rests on the flow of new buyers. A price far above its long mean shows a run of buying that the flow of new money can't keep up, as in the bubble episodes that Phillips, Shi and Yu's tests date in bitcoin and ether (Corbet, Lucey and Yarovaya, 2018). When the run stops, the fall is large. So the rule gives up the end of a run to miss most of the fall after it.

The losers are buyers who come late to a run and hold through its fall. The gain to the rule comes from the bills that it holds in those quarters.

## The sources

- Trace Mayer's "Mayer Multiple", a practitioner's indicator: bitcoin's price over its 200-day moving average. It is widely reported that buying when the multiple was above 2.4 gave worse long-run results than buying at other times. Its page, mayermultiple.info, now redirects to a chart, so this thesis couldn't read the rule, the sample or the dates in the source. It states no sample end or publication date that this thesis could read, so the spec gets no `source` and the backtest no split by it. The 200-bar window and the 2.4 cap are the reported values, fixed before the test, with no sweep.
- Corbet, S., Lucey, B. and Yarovaya, L. (2018). Datestamping the Bitcoin and Ethereum bubbles. *Finance Research Letters* 26, 81–88. The bubble episodes in the two coins.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Horizon: `quarterly`.
- Parameters: `window: 200`, `cap: 2.4`.
- Score: `price`.
- When: `ratio(price, mean(price, window)) < $cap`.
- Sizing: `weights: equal`, `side: long`. Each coin is held at half the book or not at all; a coin left out is bills.

## The result expected, and what refutes it

The gate closes on few quarter starts: for bitcoin perhaps only the start of 2018, and for ether some quarters of 2017 and 2021. So the rule holds almost what `1/N` holds, and its result rests on a few quarters. Expected: a Sharpe ratio a little above `1/N`'s and a smaller drawdown, from missing the falls of 2018.

Refuted if the rule's Sharpe ratio after costs isn't above `1/N`'s, or if the quarters that it leaves out earn more than bills. With so few closed quarters, a pass is weak evidence too.
