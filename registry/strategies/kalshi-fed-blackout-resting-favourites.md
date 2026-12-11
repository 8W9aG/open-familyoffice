# Buy the favourite side of Kalshi's Fed decision markets in the blackout, and keep each order until the close

Draw `draw-1211220210`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-fed-blackout-favourites`. This thesis was written before any test. This unit is the fifth trial of the family `kalshi-fed-final-week-favourites`, after the parent `kalshi-fed-final-week-favourites`, `kalshi-fed-final-week-maker`, `kalshi-fed-blackout-favourites` and `kalshi-fed-blackout-deep-favourites`.

## The claim

From the start of the FOMC's blackout to the decision, the outcome that Kalshi's Fed markets favour wins more often than its price says. A taker who buys the favourite side, and who keeps the unfilled part of the order until the market closes, holds the full stake on the winners as on the losers. Then the favourites' edge pays for their losses, and the bankroll earns more than bills after Kalshi's taker fee.

## What failed in the family

- **`kalshi-fed-final-week-favourites`** bought the favourites as a taker in each market's last 7 days, with 2% of the bankroll. Its favourites won 40 of 42 times, but only 43 of 420 orders filled, and the mean gross exposure was 0.17%. Rejected.
- **`kalshi-fed-final-week-maker`** bid as a maker with 10%. Its bids filled less often (34 of 420), and its two losses made the excess over bills negative. Rejected.
- **`kalshi-fed-blackout-favourites`**, the unit that this draw revises, started at the blackout, 11 days before the close, with 10%. 48 of 706 orders filled, the favourites won 44 of 46, and the mean return on each position was +1.5% after the fee. But the bankroll earned +2.9% a year against bills' +3.7%. Its write-up found the cause: "the two losing positions were larger than the typical winning one: a fill takes at most each trade's size, and many winning fills bought less than the stake of 10%."
- **`kalshi-fed-blackout-deep-favourites`** added the favourites from 97c to 99c. The mean exposure went to 0.71%, but the bankroll still earned less than bills. Rejected.

The cause is in the replay. An order with no `until` fills only for one day after its decision. When it fills in part, the replay marks the market as bought, and it drops every later order for that market (`event_replay.replay`). So a winner that found one small taker trade on its first day stays small, however many trades come in the next ten days. A loss is different: when the favourite turns, many takers buy the long shot's other side cheaply, and the order often fills in full. So the family's partial fills fell mostly on the winners.

This revision changes one thing. **Each order stays on the book until the market closes** (`until` = the contract's close). Each day, the part of its budget that is not filled can fill at the later trades in which a taker bought the same side. The budget is fixed at the decision: 10% of the bankroll then. The band, the window, the stake, the taker fill and the exit stay as in `kalshi-fed-blackout-favourites`. So the trial measures only the effect of the resting order.

## The mechanism

The FOMC avoids surprising markets. Its members speak in public until the blackout, and in that time they lead traders to the decision that the committee will take. During the blackout, they say nothing in public about policy. So from the start of the blackout, the favourite outcome is usually the one that the committee has signalled. Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win much less often than their price says, and dear ones slightly more often. The rule buys the dear side from the buyers of the long shot.

The family's trials agree with the first part: the favourites won 95% to 96% of the time, and each position earned +1.0% to +1.5% on its cost. The resting order doesn't change who loses to the rule. It changes how much the rule holds when it is right.

The risk: an order that rests keeps buying after its decision, also when the price leaves the band. If the favourite turns, the order can buy the falling side at the takers' prices, after the news. A taker who bought the same side then is the evidence of the price, so the replay fills only where such a trade exists. And if the favourite goes to 99c or more, the order buys at that price, which earns little.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other trials did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout from the second Saturday before a meeting. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## What the dependency graph says

`KALSHI-FED` is a stream of event contracts, not a series with daily closes. It has no ticker report in `docs/tickers/`, and the graph has no edges into it. The rule uses no edge.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 11 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.97, buy yes. From 0.03 to 0.20, buy no. Else nothing.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size. The order stays on the book until the market closes. Each day it fills with the part of its budget that is left. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill. While the order is on the book, the replay drops the rule's later orders for that market.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, with this spec's parameters, and with each order's `until` set to its contract's close.

## The result expected, and what refutes it

Expected: about the same number of markets bought as the parent's 48, but a larger mean cost for each winning position, a mean gross exposure above the parent's 0.40%, a win rate near 95%, and a mean excess return over bills above 0.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the exposure rises but the win rate falls, the orders that rest bought the favourites that turned, and the resting order adds losses, not size.
