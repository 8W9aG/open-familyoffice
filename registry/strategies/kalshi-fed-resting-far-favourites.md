# Buy the favourite side of Kalshi's Fed decision markets one to four months out, and keep each order on the book while the market is in the window

## The claim

Far from expiry, Kalshi's Fed decision markets underprice the favourite, because buyers won't lock up money for months (Page and Clemen, 2013). The family's taker trial, `kalshi-fed-long-dated-favourites`, earned +4.6% a year against bills' +3.7%, but 267 of its 11,592 daily orders filled, and each fill was cut at one day, so it held a mean gross exposure of only 5.6% with a 2% stake. The maker trial, `kalshi-fed-favourites-maker`, filled less (188) and was adversely selected (Sharpe −0.48). This revision keeps the taker's fill, which the family's evidence favours, and fixes the taker's size: the part of the order that is not filled stays on the book until the market leaves the window, 30 days before its close. In the blackout family the same change raised the money staked 4.7 times with no fall in the win rate (`kalshi-fed-blackout-resting-favourites`). The claim is that resting orders buy more of the same underpriced favourites, so the excess over bills grows enough for its noise to pass the harness.

## The mechanism

The bias is the parent's. A contract on Kalshi is paid in full when bought, and the money is locked until the decision. A trader who wants a return on money buys a favourite at 90c only if it wins by enough more than 90% of the time to pay for months of lock-up. So far from expiry, fewer people buy the favourite than its odds justify, and the rule is paid for holding the capital that others won't hold. The longshot buyers, who overpay (Bürgi, Deng and Whelan, 2025), lose to it.

What failed in the family was size, not sign. Far from the close, the Fed markets trade thinly. A one-day order fills only at the few taker trades on the favourite side that day, and a partial fill ends it. A resting order fills at each later taker trade on the favourite side, day after day, until its stake is spent or the market comes within 30 days of its close. It is still a taker's order: it pays the price that some seller asked, so it isn't the maker's adversely selected fill. The replay also cancels a taker's resting order at the series' next scheduled event (#2852), such as an earlier FOMC meeting; the rule places it again the next day, at that day's last price, if the market is still in the window and in the band.

The risk is that an order that rests buys more of the favourites that turn: a favourite that sellers keep offering for weeks may be one that is becoming less likely. The test measures that through the win rate of the settled positions.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), May 2013, reviewed in `docs/literature/prediction-market-calibration.md`. Far from expiry, prices are biased toward 50c, and the bias grows with the time to expiry. The source states its issue as May 2013 and no last day of its data, so the spec gives `published: 2013` and no `sample_end`, as the family's other trials do. All of Kalshi's data, from 2021, is after it.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", reviewed in `docs/literature/kalshi-makers-takers.md`. Takers who buy cheap contracts lose most on Kalshi.
- The family `kalshi-fed-far-favourites`: its first trial (100 to 30 days, from 80c, Sharpe +0.01), `kalshi-fed-long-dated-favourites` (120 to 30 days, from 75c, Sharpe +0.35) and `kalshi-fed-favourites-maker` (the same as a maker, Sharpe −0.48). All rejected.
- The resting order comes from `kalshi-fed-blackout-resting-favourites` in the other Fed family (Sharpe +0.22, rejected), where it raised the stake filled and kept the win rate.

## What the dependency graph says

`KALSHI-FED` is a stream of event contracts with no price series. Its report (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`) says in section 4 that the graph has no edge to or from it. The rule uses no edge. The report's calibration table (a favourite above 90c 30 days out won 246 of 246 times) was read after the family's trials and isn't a source of this rule: the band and window are the parent's, unchanged.

## The exact rule

- Series: Kalshi's `KXFED`, with its earlier `FED-` markets.
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 30 to `days_to_close` = 120 days later. Each market is bought at most once (in one order, which may fill over many days).
- Favourite: the last traded yes price before the decision. From `low` = 0.75 to `high` = 0.95 buy yes; from 0.05 to 0.25 buy no. Else nothing. These are the parent's parameters, unchanged, so that only the order's life differs.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, at later trades in which a taker bought the same side, up to each trade's size, with Kalshi's taker fee. The part not filled stays on the book until `min_days_to_close` days before the close, or the series' next scheduled event, whichever is first. Then a new order may be placed at the next decision.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: about as many markets filled as the parent's 267 or more, a mean gross exposure well above the parent's 5.6%, a win rate of the settled positions no lower than the parent's, a return a year above the parent's +4.6%, and a Sharpe ratio above +0.35.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the exposure rises but the excess over bills falls, the orders that rest bought the favourites that turned, and resting adds losses, not size.
