# Bid for the favourite side of Kalshi's Fed decision markets one to four months out, as a maker

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** Far from expiry, Kalshi's Fed markets underprice the favourite, and a maker bidding at the last price earns more than a taker.
- **Rule:** From 120 to 30 days before each market closes, bid at the last price for yes at 75c to 95c or no at 5c to 25c with 2% of the bankroll, held to payout.
- **Result:** Sharpe −0.49 and +2.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.5%; rejected.

## The claim

Far from expiry, Kalshi's Fed decision markets underprice the favourite, because buyers won't lock up money for months (Page and Clemen, 2013). The family's two trials bought the favourite as takers, and 98% of their orders found no taker trade to fill at. This revision buys the same favourites as a maker: it bids at the last traded price, and it fills only when a seller trades through that bid. As a maker, the rule pays a quarter of the taker's fee and doesn't pay the spread. The return on the bankroll, after fees and with the money tied up for one to four months, is above the bill rate, and it is large enough for its noise to pass the harness.

## The mechanism

The bias is the same as in `kalshi-fed-long-dated-favourites`. A contract on Kalshi is paid for in full when bought, and the money is locked until the decision. A trader who wants a return on money buys a favourite at 90c only if it wins more than 90% of the time by enough to pay for months of lock-up. So, far from expiry, fewer people buy the favourite side than its odds justify, and its price stays low. The rule is paid for holding the capital that others don't want to hold.

That family failed in two ways. The edge after the taker's fee was small: +4.6% a year against bills' +3.7%. And far from the close, the Fed markets trade thinly: almost no taker buys the favourite side, so almost no order filled, and the 267 fills over five years were too few for the edge to show through the noise. A maker meets the other flow. Far from the close, the takers buy the longshot side, which is the side that the bias says they overpay for. Each such trade sells the favourite to a maker. Bürgi, Deng and Whelan (2025) find that on Kalshi, takers lose much more than makers, and that makers who buy at 50c and over earn about 1.9% after fees. So the rule takes the side of the longshot buyers, at its own price, and pays the lower fee.

The cost of a maker is adverse selection. A seller who trades through the bid may know that the favourite has become less likely, as when the Fed surprised in 2022. The test measures whether the edge survives that.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), May 2013, reviewed in `docs/literature/prediction-market-calibration.md`. Far from expiry, prices are biased toward 50c, and the bias grows with the time to expiry. The source states its issue as May 2013 and no last day of its data, so the spec gives `published: 2013` and no `sample_end`, as the parent unit does. All of Kalshi's data, from 2021, is after it.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", reviewed in `docs/literature/kalshi-makers-takers.md`. Takers lose more than makers on Kalshi, and the review asks for the fill type to be an explicit setting of a backtest.
- The family: `kalshi-fed-far-favourites` (100 to 30 days, from 80c, Sharpe +0.01, rejected) and `kalshi-fed-long-dated-favourites` (120 to 30 days, from 75c, Sharpe +0.35, rejected). Both filled as takers.

## The exact rule

- Series: Kalshi's `KXFED`, with its earlier `FED-` markets.
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 30 to `days_to_close` = 120 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.75 to `high` = 0.95, bid for yes. If it is from 0.05 to 0.25, bid for no. Else bid nothing. These are the parent unit's parameters, unchanged, so that only the fill differs.
- Limit: the side's price at that last trade.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a maker, at the limit, within one day of the decision and before the close. The bid fills against each later trade in which a taker bought the other side at a price for this side strictly below the limit, up to that trade's size. A trade at the limit itself doesn't fill, because the queue ahead of the bid is unknown. Kalshi's maker fee is paid on each fill. A bid that doesn't fill is placed again the next day at the new last price, while the market stays in the window and the band.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day. Kalshi's interest on open positions isn't credited.
- Benchmark: cash.

The replay couldn't fill an order as a maker when this thesis was written. #1699 added that fill to `open_familyoffice/betting/event_replay.py`, with its tests, and merged before this unit ran.

## The result expected, and what refutes it

Expected: many more fills than the taker trials' 267, a return a year on the bankroll above bills and above the parent's +4.6%, and a Sharpe ratio above the parent's +0.35.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the rule fills more but earns less than the parent, the fills are adversely selected: the sellers who trade through the bid know more than the bid.

## The test

`scripts/backtest.py kalshi-fed-favourites-maker --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 3 December 2026, 1,979 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/macro/kalshi_fed_favourites_maker.py`. It chooses the markets and sides with the family's `step` and this spec's parameters, which are the parent's, and gives each order the limit of its side's last traded price. The run was the unit's only run. The family's two other members ran again with it, so that each counts 3 trials.

## The result

**Rejected.** The rule made +2.1% a year against bills' +3.7% a year, with a Sharpe ratio of −0.48, a volatility of 3.3% a year and a largest drawdown of 6.5%. The mean excess over bills was −0.004% a day, so the excess check failed. The deflated Sharpe ratio was 0.017 over the family's 3 trials, and StepM did not reject a zero alpha. The mean gross exposure was 4.0%, and the rule held a position on 90% of days.

Of 11,592 daily orders, 188 filled, fewer than the parent's 267. Kalshi's maker fees came to 0.22% of the starting capital, against the parent's 1.15% as a taker.

**The thesis was refuted.** The maker bid filled less often than the taker order, not more. Far from the close, sellers rarely trade through the last price of the favourite side. When they did, the favourite did worse than when a taker bought it: the rule paid less in fees and still earned less than the parent. This is the adverse selection that the thesis named as the refutation. A seller who trades through the bid on a Fed favourite months out tends to know, or to see, that the favourite has become less likely. So the cheaper fill isn't a free gain: the family's small edge as a taker came partly from buying only when another taker also wanted the favourite.

All 1,979 periods are after the source's publication in 2013. There the mean excess was −0.004% a period, below 0, so the edge did not hold after the source.

The family's other members keep their verdicts. With 3 trials, `kalshi-fed-long-dated-favourites` now has a DSR of 0.494 and `kalshi-fed-far-favourites` 0.209, both rejected as before.

## What the unit had to do without

- **No order book.** A bid fills only when a trade goes through its price, so a fill at the limit itself, with the bid at the front of the queue, is never counted. A real maker at the front would fill more often, and those fills may be less adversely selected than the trades through the price. The order book in the parent's `wanted` would test that.
- **A limit at the last price only.** The bid could rest below the last price, to be paid for the adverse selection. This unit tested one limit, so as not to fit it.
- **No interest on positions,** as in the parent.

## The literature

Page and Clemen (2013) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`. No new source was read, so no literature issue was opened.
