# Buy the favourite side of Kalshi's Fed decision markets one to four months out

## In brief

- **Claim:** Far from expiry, Kalshi's Fed decision markets underprice the favourite, because buyers won't lock up money for months.
- **Rule:** From 120 to 30 days before each market closes, buy yes at 75c to 95c or no at 5c to 25c with 2% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe +0.37 and +4.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.0%; rejected.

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

## The test

`scripts/backtest.py kalshi-fed-long-dated-favourites --family` replayed the rule on every `KXFED` and `FED-` market from 2 July 2021 to 3 December 2026, 1,979 daily periods, with `open_familyoffice/betting/event_replay.py`.

This unit is a revision of `kalshi-fed-far-favourites`, and its spec names that family. That unit was drawn before this one (draw-1203114317) and merged while this one was tested. It has the same claim, source and series, with a window from 100 to 30 days and a band from 80c. This draw came to the same idea alone. Its rule, a window to 120 days and a band from 75c, was written before the earlier unit's result was read. So it counts as a second trial of one idea, and the deflated Sharpe ratio of each member counts both. The step is the earlier unit's `step` (`open_familyoffice/strategies/kalshi/macro/kalshi_fed_long_dated_favourites.py` imports it), with this spec's parameters. Before the merge, this unit's own copy of the same step gave the same returns. It ran once more after its docstring changed, with the same result.

## The result

**Rejected.** The rule made +4.6% a year against bills' +3.7% a year, with a Sharpe ratio of +0.35, a volatility of 2.4% a year and a largest drawdown of 2.3%. The mean excess over bills was +0.002% a day, above 0, so the excess check passed. The mean gross exposure was 5.6%, and the rule held a position on 91% of days, so unlike `kalshi-macro-favourites` it did put money at risk. But the deflated Sharpe ratio was 0.694 over the family's 2 trials, under the level of 0.95 (0.785 as 1 trial), and StepM did not reject a zero alpha at a family-wise error of 10%. So the edge is too small, for its noise over five years, to tell from luck.

Of 11,592 daily orders, 267 filled at a later taker trade on the same side within a day. Kalshi's fees came to 1.15% of the starting capital. Most orders found no taker trade on the favourite side: far from the close, the Fed markets trade thinly.

**Correction, 31 December 2026.** That last sentence misreads the count. The step orders a market again each day while its price stays in the band, and the replay counts the order even when it holds the market already. Counted by market, the rule ordered 322 markets and filled 271 of them, at a median cost of 97 dollars, where a full stake is about 2,000. So the size of each fill was the limit, not the lack of one. The same holds for "98% of orders found no fill" below. `polymarket-fed-far-favourites` found this. The returns and the verdict don't change.

**The thesis held in sign, not in strength.** The favourite side earned a little more than bills after fees and after the capital was tied up, which is what Page and Clemen predict. It did not earn enough to pass the harness. The wider window and band did better than the family's first trial, which made +3.7% a year with a Sharpe of +0.01 and now has a DSR of 0.394. Its verdict doesn't change. But two trials that differ only in their bands are a search, and the better of the two is the one that a search finds by chance. All 1,979 periods are after the source's publication in 2013, so the whole test is out of sample: there the mean excess was +0.002% a period, above 0.

## What the unit had to do without

- **No order book.** An order fills only at a later taker trade on the same side, so 98% of orders found no fill. A maker order on the favourite side, or a fill at the quoted ask, might have bought most of them.
- **No interest on positions.** Kalshi may pay interest on money held in open positions. The replay pays bills only on idle cash, so it charges the lock-up in full. Any interest paid would go straight to this rule's excess, because the rule is paid for the lock-up.
- **One series, five years, no crisis.** The sample holds the 2022 hiking cycle and the 2024 to 2025 cuts, but none of the crisis windows.

## The literature

Page and Clemen (2013) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`. No new source was read, so no literature issue was opened.
