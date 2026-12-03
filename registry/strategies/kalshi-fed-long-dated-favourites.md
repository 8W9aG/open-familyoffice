# Buy the favourite side of Kalshi's Fed decision markets one to four months out

## The claim

A prediction market's prices far from expiry are pulled toward 50c: favourites are underpriced and longshots overpriced, and the gap shrinks as the event comes near. On Kalshi's Fed rate decision markets, buy the favourite side of each market from 120 to 30 days before it closes, as a taker who pays Kalshi's fee, and hold it to its payout. The return on the bankroll, after fees and with the money tied up for one to four months, is above the bill rate.

## The mechanism

Page and Clemen (2013) explain the bias by a cost of capital. A contract on Kalshi's Fed markets is paid for in full when bought, and the money is locked until the decision. A trader who wants a return on money will buy a favourite at 90c only if it wins more than 90% of the time by enough to pay for months of lock-up. A longshot at 10c locks up little money, so the same trader minds the lock-up less. So, far from expiry, fewer people buy the favourite side than its odds justify, and its price stays low. The losers are the buyers of the longshot side, who pay too much for a small chance of a large payout, and the holders of the favourite side who sell it early. The rule is paid for holding the capital that others don't want to hold, so it must earn more than bills to be an edge: the replay credits bills only on idle cash, so it charges the lock-up in full.

Fed decisions are a good test. The meetings are scheduled, the market's prices can be checked against the fed funds futures that professionals trade, and favourites months out are common: a hold or a move priced at 80c is a usual state of these markets.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), May 2013, reviewed in `docs/literature/prediction-market-calibration.md`. On Intrade contracts started from August 2002 to February 2007, prices are close to calibrated near expiry and biased toward 50c far from it, and the bias grows with the time to expiry. A rule that buys favourites earned 5.25% a contract in their test period without a discount, and about zero at a 15% discount rate. The source states its issue as May 2013 and no last day of its data. So the spec gives `published: 2013` and no `sample_end`. All of Kalshi's data, from 2021, is after it.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi, and the finding that takers lose more than makers.
- `kalshi-macro-favourites`: the favourite side of the CPI and payrolls markets in their last week was rejected, with a Sharpe of −0.63 and an exposure under 1%. Page and Clemen predict the bias is small in the last week. This unit tests the horizon that they say holds the bias, on another series.

## The exact rule

- Series: Kalshi's `KXFED` (the upper bound of the federal funds target after each FOMC meeting, with its earlier `FED-` markets). Each market is one threshold for one meeting, such as "the upper bound is above 4.25% after the March meeting".
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days` = 30 to `max_days` = 120 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.75 to `high` = 0.95, buy yes. If it is from 1 − `high` = 0.05 to 1 − `low` = 0.25, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day. Kalshi's interest on open positions, if any, isn't credited.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a return on the money staked of a few percent over one to four months after fees, so a return a year on the bankroll above bills, with a mean gross exposure well above 1%, and rare large losses when the Fed surprises.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.
