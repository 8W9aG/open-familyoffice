# Bid for the favourite side of Kalshi's Fed decision markets in the week before the decision, as a maker

Draw `draw-1203211932`: a revise draw of `kalshi-fed-final-week-favourites`, for a weekly strategy in the prediction markets market. This thesis was written before any test. The unit is a new trial in the family of `kalshi-fed-final-week-favourites`, which has no `family` of its own, so the spec names `family: kalshi-fed-final-week-favourites`.

## The claim

In the week before an FOMC decision, the outcome that Kalshi's Fed markets favour wins more often than its price says. A maker who bids for the favourite side at its last traded price, and who stakes enough to hold a real position, earns more than bills after Kalshi's maker fee.

## What failed in the parent

`kalshi-fed-final-week-favourites` bought the same favourites as a taker. Its favourites won 40 of 42 times, and earned +1.1% on each dollar staked after the fee. But the harness rejected it, for two reasons:

- **Too few fills.** A taker order fills only at later trades in which another taker bought the same side. 377 of 420 orders found none.
- **Too little exposure.** With 2% of the bankroll for each market and few fills, the mean gross exposure was 0.17%, under the harness's least of 1%. So the bankroll earned mostly the bill rate.

This revision changes the two things that failed, and nothing else:

1. **It bids as a maker.** Each order has a limit at the chosen side's last traded price. The replay fills it only at later trades in which a taker bought the other side, at a price for this side strictly below the limit. In the last week, the taker of the other side is mostly the buyer of the long shot, who is the loser in the thesis. So the maker fills on the flow that the mechanism says is wrong, and not on the flow of other buyers of the favourite. Kalshi's maker fee, 0.0175 × C × P × (1 − P), is a quarter of the taker fee.
2. **It stakes 10% of the bankroll on each market,** not 2%. At a favourite's win rate near 95% and a price from 80c to 97c, 10% is far under the Kelly fraction. A single loss costs 10% of the bankroll.

The bands (80c to 97c), the window (the last 7 days) and the series stay as in the parent.

## The mechanism

The FOMC avoids surprising markets. Its members speak in public until the blackout, which starts on the second Saturday before a meeting, and in that time they lead traders to the decision that the committee will take. A week before the decision, the favourite outcome is usually the one the committee has signalled. Bürgi, Deng and Whelan find that on Kalshi, cheap contracts win much less often than their price says, and that makers earn more than takers. The losers are the buyers of the long shot, who pay a few cents for a surprise cut or hike.

The risk is adverse selection. `kalshi-fed-favourites-maker` bid as a maker 30 to 120 days out and lost: the sellers who traded through its bid knew, or saw, that the favourite had become less likely. In the last week the committee has already spoken, so there is less news left for a seller to know. That is the test: whether the trades through the bid in the last week are long-shot buyers or informed sellers.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees, where takers lost. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the parent did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 0 to `days_to_close` = 7 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.97, bid for yes. From 0.03 to 0.20, bid for no. Else nothing.
- Limit: the chosen side's price at the market's last trade.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a maker, at the limit, only at trades within one day of the decision in which a taker bought the other side at a price for this side strictly below the limit, up to each trade's size. Kalshi's maker fee is paid on each fill. An unfilled order is placed again the next day.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the maker step of `kalshi-fed-favourites-maker` with this spec's parameters, so the unit has no rule code of its own.

## The result expected, and what refutes it

Expected: more fills than the parent's 43, a mean gross exposure of at least 1%, and a mean excess return over bills above 0, with a win rate of the favourites near the parent's 95%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the rule fills more often but its favourites win less often than the parent's, the trades through the bid are adversely selected, as in `kalshi-fed-favourites-maker`.
