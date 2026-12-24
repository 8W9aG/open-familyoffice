# Bid for the favourite side of Kalshi's quarterly GDP markets in their last three weeks, as a maker

Draw `draw-1203225111`: a revise draw for a quarterly strategy in the prediction markets market, of `kalshi-gdp-favourites`. This thesis was written before any test. This unit is a new trial in the family of `kalshi-gdp-favourites`. It does not replace that unit, whose result stays published.

## In brief

- **Claim:** Before the BEA's advance estimate, a maker who bids for Kalshi's GDP favourite at its last price earns more than bills.
- **Rule:** In each GDP market's last 21 days, bid at the last price for yes at 85c to 97c or no at 3c to 15c with 5% of the bankroll, as a maker, held to payout.
- **Result:** Sharpe −0.20 and +3.3% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.8%; rejected.

## The claim

In the last three weeks before the BEA's advance estimate of a quarter's GDP growth, a maker who bids for the favourite side of each Kalshi GDP market, at the side's last traded price, earns more than bills after Kalshi's maker fee.

## What failed in the parent

`kalshi-gdp-favourites` bought the same favourites as a taker, and it was rejected: Sharpe −0.05, +3.6% a year against bills' +3.7%. Two things failed:

- **The price and the fee.** Its favourites won 90% of the time at prices of 85c to 97c, which is about what the price said. The taker paid the price of a later taker trade and the taker fee, 0.07 × P × (1 − P) a contract, and lost 2.1% on each dollar staked.
- **The fills.** Only 117 of 1,742 orders found a later taker trade on their side, so the mean gross exposure was 0.49%.

## The mechanism

Bürgi, Deng and Whelan (2025) find that on Kalshi the makers earn more than the takers, at each price. A maker sells the takers' demand for immediacy. The takers of the cheap side of a GDP market pay for a large miss of the nowcast, and a maker who bids for the dear side takes the other side of their trades. The maker's fee is a quarter of the taker's: 0.0175 × P × (1 − P) a contract. At 90c that is about 0.16c in place of 0.63c, before the rounding to the cent. And the bid can fill when a taker sells the favourite, which the parent's taker order could not use. So the change attacks both of the parent's failures.

The risk is adverse selection. The replay fills a bid only when a taker of the other side trades through it, that is, when the favourite's price falls below the bid. A new monthly release that moves the nowcast against the favourite makes such trades. So the fills may come most often when the favourite has become less likely, and the bid then pays more than the new price.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, takers lost much more than makers, and cheap contracts won less often than their price says. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, as the parent's spec does, and the write-up reports the span after April 2025 by hand.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.
- The parent's write-up, `registry/strategies/kalshi-gdp-favourites.md`, and the maker revisions of the Fed units, `kalshi-fed-final-week-maker` and `kalshi-fed-favourites-maker`, which use the same maker step on another series.

## The exact rule

- Series: Kalshi's `KXGDP`, with its earlier `GDP-` markets (the ticker `KALSHI-GDP`), as in the parent.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 21 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.85 to `high` = 0.97, bid for yes. If it is from 1 − `high` = 0.03 to 1 − `low` = 0.15, bid for no. Else bid for nothing.
- Limit: the chosen side's price at the market's last trade.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision.
- Fill: as a maker, at the limit, only when a later trade in which a taker bought the other side puts this side's price strictly below the limit, up to that trade's size, within one day. Kalshi's maker fee, 0.0175 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The parameters are the parent's, unchanged, so that the only change is the maker's bid. They are not searched. The step is the `step` of `kalshi-fed-favourites-maker`, with this spec's parameters.

## The result expected, and what refutes it

Expected: more fills than the parent's 117, a return on each dollar staked above 0 after the maker fee, and a small excess of the bankroll over bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the fills come mostly when the favourite has fallen and the favourites that fill win less often than their limit says, the adverse selection explains the refutation.

## The test

`scripts/backtest.py kalshi-gdp-favourites-maker --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's GDP markets, from July 2021 to 3 December 2026, with the parent's stored `KALSHI-GDP` series. It ran once. The same command reran the parent, so that its record counts the family's 2 trials.

## The result

**Rejected.** The bankroll earned +3.3% a year, against bills' +3.7% a year, with a Sharpe ratio of −0.20 and a drawdown of 4.8% (`backtests/kalshi-gdp-favourites-maker.json`). The deflated Sharpe ratio is 0.27, against the level of 0.95, over 2 trials, and StepM doesn't reject. The mean excess over bills is below 0. The mean gross exposure was 0.38%, under the harness's least of 1%. Fees were 0.09% of the starting capital, against the parent's 0.64%.

The rule gave the parent's 1,742 orders, and 98 of them filled, against the parent's 117. 98 positions settled. Their favourites won 87 times, 89%, and 11 lost the whole stake. The mean return on each dollar staked was −3.1% after the fee, against the parent's −2.1%.

**The thesis did not hold.** The maker paid a seventh of the parent's fees, but it lost more on each dollar staked. A bid at the last price filled only when a taker of the other side traded through it, that is, when the favourite's price fell. The same 11 full-stake losses came from fewer fills, so the losses were a larger share. This is the adverse selection that the thesis named: the bids filled most when the favourite had become less likely. The maker did not fill more often either. So neither of the parent's failures was fixed. This matches the Fed maker revisions, `kalshi-fed-final-week-maker` and `kalshi-fed-favourites-maker`, which were also rejected.

**After the source.** The main source's sample ends in April 2025. The bankroll's excess over bills was −1.19% a year before May 2025, with a Sharpe ratio of the excess of −0.59. It was +1.62% a year after it, with a Sharpe ratio of the excess of +1.19. The span after it has about 19 months and six GDP releases, and its gain comes from a few settlements. So it is not evidence of an edge. By the same calculation the parent's excess was −0.13% a year before and −0.11% a year after. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

## What it had to do without

- **No order book.** A bid fills only at later trades that go through it. The replay can't see the queue at the bid, or a quote that would let the bid rest one cent better. 1,644 of 1,742 bids found no such trade.
- **No independent nowcast.** The rule reads the favourite from Kalshi's own price. The adverse selection would be smaller if the rule bid only where a nowcast such as GDPNow put the threshold far away, so that a new release would rarely move the price through the bid.
- **A short sample.** About 22 quarters, with about ten thresholds each.

## Datasets wanted

The parent's `wanted` entries cover both: Kalshi's historical order book, for the queue at the bid, and the Atlanta Fed's GDPNow nowcasts as published, for an independent probability of each threshold. They are under `wanted` in the parent's spec, so this spec doesn't repeat them.

## Literature

`docs/literature/kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. Open issues already cover the Kalshi calibration studies (#943) and GDPNow's model paper (#1769), so no new literature issue was opened.

## Note, 4 December 2026

`kalshi-gdp-far-favourites` (draw `draw-1204051446`) revised the family to buy the favourites 21 to 100 days before the close, and was rejected. With the family's 3 trials, this unit's deflated Sharpe ratio is 0.15, and its verdict stays rejected.
