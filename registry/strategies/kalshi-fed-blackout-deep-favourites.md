# Buy the favourite side of Kalshi's Fed decision markets in the blackout, up to 99c

## The claim

From the start of the FOMC's blackout to the decision, the favourite side of Kalshi's Fed markets wins more often than its price says, and most of all at the deepest favourites, from 97c to 99c. A taker who also buys those favourites fills on more days, and earns more than bills after Kalshi's taker fee.

## What failed in the family

- **`kalshi-fed-final-week-favourites`** bought favourites from 80c to 97c as a taker in each market's last 7 days, with 2% of the bankroll. Its favourites won 40 of 42 times, but only 43 of 420 orders filled, and the mean gross exposure was 0.17%, under the harness's least of 1%.
- **`kalshi-fed-final-week-maker`** bid as a maker with 10%. Its bids filled less often (34 of 420), and its two losses made the excess over bills negative.
- **`kalshi-fed-blackout-favourites`** started at the blackout, 11 days before the close, with 10%. It filled 48 of 706 orders, and its favourites won 44 of 46 times, at +1.5% on each position's cost. But the mean exposure was 0.40%, and its two losses made the excess negative. The longer window did not cost win rate, but it added only 5 fills.

So in each trial the window and the stake changed, and the fills stayed few. Each trial kept the band from 80c to 97c. In the blackout, most of a Fed market's thresholds are far from the rate that the committee signalled, so their favourites are priced above 97c. The band left out all of them.

This revision changes one thing: **`high` goes from 0.97 to 0.99.** It buys yes from 80c to 99c, and no from 1c to 20c. The window (11 days), the stake (10%), the taker fill, the series and the exit stay as in `kalshi-fed-blackout-favourites`. So the change in the result comes from the deeper favourites only.

## The mechanism

The FOMC leads traders to its decision before its blackout, and in the blackout its members say nothing in public about policy. A threshold one or two steps from the signalled rate then needs a surprise that the committee has said it will not give.

Bürgi, Deng and Whelan find that on Kalshi, contracts priced at 10c or less lost over 60% of their cost, and dear contracts won slightly more often than their price said. The bias is largest at the cheapest contracts. The buyers of a 1c to 3c long shot on a surprise move of 50 bp lose to the seller of it, and a taker who buys the favourite side at 97c to 99c takes the same side as that seller.

The risk is twofold:

- A win at 99c pays 1c on each contract, and a loss loses all of it. One loss in 100 takes the whole edge at 99c.
- Kalshi's taker fee, 0.07 × C × P × (1 − P), is rounded up to a cent on each fill. At 99c a fill of a few contracts pays a cent of fee, which can be as much as its gain. So small partial fills at the deepest prices may lose money even when they win.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other trials did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 11 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.99, buy yes. From 0.01 to 0.20, buy no. Else nothing.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, rounded up to the cent, is paid on each fill. An unfilled order is placed again the next day.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, as in the family, with this spec's parameters. So the unit has no rule code of its own.

## The result expected, and what refutes it

Expected: many more fills than the parent's 48, a mean gross exposure of at least 1%, a win rate above 97% on the new fills from 97c to 99c, and a mean excess return over bills above 0.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the deep favourites fill but lose money after the fee, the rounding of the fee on small fills takes the edge, or the deep favourites are priced fairly.
