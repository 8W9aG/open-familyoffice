# Follow a week's large move in Kalshi's Fed, CPI and payrolls markets, read from each week's volume-weighted price

Draw `draw-1204073748`: a revise draw for a monthly strategy in the prediction markets market. It revises `kalshi-momentum`, as a new trial in its family. This thesis was written before any test.

## The claim

`kalshi-momentum` read a week's move from two single trades: the last trade now and the last trade a week earlier. One small trade can make that move, and the model that the rule rests on is about underreaction to information, not to one order. So read the move from the volume-weighted mean yes price of each of two weeks, and follow it only when each week traded at least 100 contracts. Then the side that the move favours wins more often than its price says, by more than Kalshi's taker fee, and the return on the bankroll is above the bill rate.

## What failed in kalshi-momentum

- Its result was Sharpe +0.07 and +4.0% a year against bills' +3.7%, rejected. Its positions earned +1.0% on each dollar staked, about the fee's cost of the edge.
- CPI moves continued (+25.2% on each dollar), but payrolls (−17.8%) and Fed (−51.5%) moves reversed. The write-up's reading was that many payrolls and Fed moves were noise in thin trading, and it named "a move read from the last trades, which may be one small trade" as a thing the unit did without.
- 1,008 of 1,296 orders found no later taker trade on their side within a day.

This revision changes only how the move is read. It keeps all three series, the 30-day window, the 15c move, the 85c cap and the 2% stake. It doesn't choose CPI alone, because that choice would be fitted to the earlier result.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the price underreacts to news when each trader can invest only a bounded amount of money. The traders who disagree with the news stay, so the price moves part of the way and keeps moving the same way. A move in the volume-weighted price over a week, on at least 100 contracts each week, is a move at which many contracts changed hands. It is more likely to be the market's response to news than a move of the last trade, which one small order can make. So the volume-weighted move keeps the underreaction that the model predicts and drops more of the noise, which reverses. The losers are the traders who keep betting against the news. A market that trades more each week also has more later taker trades, so more orders fill.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.
- `kalshi-daily-vwap-reversal` reads a day's move from volume-weighted prices in the same way, with the same 100-contract least, for the opposite claim on a shorter horizon.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the volume-weighted mean yes price of the market's trades in the last `lookback` = 7 days, and p0 is that price for the 7 days before them. A trade at the start of a span is not in it; a trade at its end is. A market is skipped when either span traded fewer than `min_contracts` = 100 contracts.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a mean excess return over bills above 0, with a higher return on each dollar staked than `kalshi-momentum`'s +1.0%, and fewer payrolls and Fed positions that reverse.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. It is also refuted as a revision if the return on each dollar staked is not above `kalshi-momentum`'s +1.0%: then reading the move from volume did not remove the noise.
