# Bid for the favourite side of Kalshi's quarterly GDP markets in their last three weeks, as a maker

Draw `draw-1203225111`: a revise draw for a quarterly strategy in the prediction markets market, of `kalshi-gdp-favourites`. This thesis was written before any test. This unit is a new trial in the family of `kalshi-gdp-favourites`. It does not replace that unit, whose result stays published.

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
