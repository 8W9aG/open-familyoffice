# Buy the favourite side of Kalshi's Fed decision markets one to four months out, and keep each order on the book while the market is in the window

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** Far from expiry, Kalshi's Fed markets underprice the favourite, and a resting taker order buys enough of it to beat bills.
- **Rule:** From 120 to 30 days before the close, buy yes at 75c to 95c or no at 5c to 25c with 2% of the bankroll, resting until 30 days out.
- **Result:** Sharpe −0.00 and +3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 17.1%; rejected.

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

## The test

`scripts/backtest.py kalshi-fed-resting-far-favourites --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 16 December 2026, 1,992 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_resting_far_favourites.py`: the family's `step` with the spec's parameters, which are the parent's, and each order's `until` set to 30 days before its contract's close. The run was the unit's only run. The family's three other trials ran again with it, so that each record counts the family's 4 trials. The counts of wins, losses and gains below come from the same replay, read again after the run.

## The result

**Rejected.** The bankroll earned +3.6% a year against bills' +3.7% a year, with a Sharpe ratio of −0.01, a volatility of 5.3% a year and a largest drawdown of 17.1% (`backtests/kalshi-fed-resting-far-favourites.json`). The mean excess over bills was −0.0001% a day, so the excess check failed. The deflated Sharpe ratio was 0.211 over the family's 4 trials, and StepM did not reject a zero alpha. The mean gross exposure was 13.2%, and the rule held a position on 91% of days. Kalshi's taker fees came to 2.84% of the starting capital.

Of 11,748 daily orders, 274 filled, against 262 for `kalshi-fed-long-dated-favourites` in the same run. The rule spent 2.4 times as much money on contracts as that trial ($284,549 against $117,692). By 16 December 2026, 244 positions had settled. The favourite won 218 of them (89.3%), against 210 of 233 (90.1%) for the one-day order. The mean position's return on its cost was +0.85% after the fee, against +0.61%. But the net gain in money fell, from $5,949 to $3,706: the wins grew from $15,209 to $36,368, and the losses grew from $9,260 to $32,662.

**The thesis was refuted,** by the clause that it gave: the exposure rose, and the excess over bills fell. The resting order did fill the stake, but it filled it most fully on the favourites that turned. A one-day order on a favourite that later lost usually filled only in part: its two largest losses were about $2,000 and the rest under $800. A resting order filled most losers to the whole 2% stake: its six largest losses were each about $2,050 to $2,100, in June, July and September 2022, and in June and November 2024. Far from the close, a favourite that sellers keep offering for days or weeks is one that some sellers think is becoming less likely, and the resting order buys from each of them. That is the adverse selection that sank the maker trial, reached in another way: the taker's edge in the family came partly from buying only what other takers wanted on the same day.

So the family's problem is not only the fill. Across four trials, the favourite side one to four months out earns about the bill rate on Kalshi's Fed markets, and each way to buy more of it buys more of the losers.

**After the source.** All 1,992 periods are after the source's publication in 2013. There the mean excess was −0.0001% a period, below 0, so the edge did not hold after the source.

The family's three other trials keep their verdicts, rejected. With 4 trials, `kalshi-fed-long-dated-favourites` now has a DSR of 0.466, `kalshi-fed-far-favourites` 0.228 and `kalshi-fed-favourites-maker` 0.033. Their records now run to 16 December 2026, so their numbers moved a little from their write-ups.

## What the unit had to do without

- **No order book.** A taker's order fills only at later taker trades on its side, so a fill against a resting offer that nobody else took is never counted. The order book in the spec's `wanted` would show the offers that the order could have bought, and whether the turned favourites were offered more heavily.
- **No limit on the price paid.** The resting order buys at each later trade's price, even after the price has fallen out of the band. A limit at the band's floor would stop it buying a favourite that is falling, but it is a new parameter, and this unit kept the parent's rule apart from the order's life.
- **No interest on positions,** as in the family.

## The literature

Page and Clemen (2013) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`. This run read no new source, so no literature issue was opened.
