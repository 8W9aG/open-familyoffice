# Bitcoin and ether trend rule that waits a day before it sells into a crash, hourly

Draw `draw-1227143809`: a revise draw of `crypto-hourly-shock-rebound`. This thesis is committed before any test.

## The claim

The rebound after an hourly crash is real, but it is too small to pay for a round trip. It can still pay when it needs no round trip of its own. A slow trend rule on bitcoin and ether sells many of its positions in or just after a crash hour. If that sale waits until 24 hours after the crash, the rule sells at a better price and makes no extra trade. So the trend rule with the wait earns a higher Sharpe ratio after costs than the same trend rule without it.

## What failed in the unit that this revises

`crypto-hourly-shock-rebound` bought a coin for the 24 hours after an hourly return below −4 standard deviations. It lost almost everything to costs. Its write-up measured the return after a crash hour before costs: over the next 24 hours, +0.58% for BTC-USD (t 2.2) and +1.45% for ETH-USD (t 3.3). A round trip pays 1.8% in taker fees at Coinbase's Intro tier, and the spread on top.

The family's three later trials kept a round trip for each crash and tried to make the crash pay for it: a deeper crash, a crash in an uptrend, and a longer hold. All were rejected. The last write-up said that another change to the hold or the filter is unlikely to help. This revision changes neither. It removes the round trip.

## The mechanism

- **Who sells in the crash hour.** Leveraged longs that a venue liquidates, and stop-loss orders. They don't choose the price, so it falls too far and recovers part of the fall in the next day.
- **What a trend rule does then.** It sells when the price falls through its line. A crash is a common way to fall through it. So the rule becomes one more forced seller, in the worst hour, and it also pays that hour's spread.
- **What the wait does.** The holder sells the same coins a day later, after the forced sellers are done. If the price comes back above the line in that day, the position may stay open, and the rule saves a round trip.
- **Who loses.** The forced sellers, whose discount the holder no longer gives away too.
- **Why it could fail.** A crash through a trend line can be news, and then the fall goes on. The wait then holds the coin through the worst day. This is the risk that the trend rule is meant to avoid.

## The sources

- Miralles-Quirós, J. L. and Miralles-Quirós, M. M. (2022), Intraday Bitcoin price shocks: when bad news is good news. *Journal of Applied Economics* 25(1), 1294–1313. The main source, as for the family. The first unit's thesis records its abstract: "clear evidence of overreaction after negative shocks", largest "between 6 and 24 hours after the event". Its full text wasn't read (#1790). It gives no sample end, so the spec uses the year of publication, 2022.
- Gârleanu, N. and Pedersen, L. H. (2013), `docs/literature/dynamic-trading-transaction-costs.md`. A trader who pays costs shouldn't trade each signal in full. A signal that is too weak to trade alone can still change when another trade is made.
- `crypto-holders-gain-hourly`, whose trend rule this unit takes unchanged.

**What is already known here.** I read the results of both parents before I wrote this. The trend rule has a net Sharpe ratio of +0.89 and is a `candidate`. So this unit's own Sharpe ratio and its deflated Sharpe ratio will mostly measure that trend rule, which was seen first. Only the gap between the two rules tests this thesis. The unit's `family` is the crash family, so its trial count leaves out the trend rule's own trial. That makes the deflated Sharpe ratio kinder than it should be.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD. The thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, Coinbase Exchange's hourly bars. Horizon: hourly.
- **The trend rule, unchanged from `crypto-holders-gain-hourly`:** the signal is the close over the volume-weighted average price of the last `window: 2160` hours, less 1. A coin opens above `open: 0.05` and closes at or below `close: 0`, with `hold: 2160`.
- **A crash hour, unchanged from `crypto-hourly-shock-rebound`:** `ratio(return(price, 1), volatility(price, 720)) < −4`. The floor of 5% in the later members was there to pay the fees. No fee is at stake here, so it is left out.
- **The wait:** a coin is also held while any of its last `wait: 24` hours was a crash hour that began with the trend rule's position open. This is `mean(crash and lag(band, 1) > 0, 24) > 0`.
- The wait never opens a position in a coin that the trend rule didn't hold just before the crash. A second crash after the trend rule has closed doesn't make the wait longer.
- **Sizing:** half the book for each coin held, long only. The rest earns three-month bills.
- **Benchmark:** the default, the two coins held long.
- **Parameters:** each is a parent's value. None is tuned, and no other value is tried.

## The result expected, and what refutes it

**Expected:** no more trades than the trend rule, a slightly longer time in the market, and a net Sharpe ratio a few hundredths above the trend rule's. The change touches only the sales near a crash hour, so it can't be large.

**Refuted if any of these is true:**

- The net Sharpe ratio is not above that of `crypto-holders-gain-hourly` over the same hours.
- In the hours that only this rule holds a coin, the coin's mean return over bills is at or below zero.
- The rule makes more round trips than the trend rule.

**A check fixed now.** The write-up compares the two rules' hourly net returns over the same hours, and gives a 90% interval for the gap in Sharpe ratio from a paired bootstrap in blocks of 30 days. If the interval holds zero, the gap is not shown, whatever its sign. It also gives the gap from September 2015 on, because BTC-USD's hourly candles before 20 July 2015 are faulty (#4300).
