# Buy the favourite side of Kalshi's Fed decision markets from the start of the FOMC blackout

Draw `draw-1203223214`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-fed-final-week-favourites`. This thesis was written before any test. This unit is the third trial of the family `kalshi-fed-final-week-favourites`, after the parent and `kalshi-fed-final-week-maker`.

## The claim

From the start of the FOMC's blackout to the decision, the outcome that Kalshi's Fed markets favour wins more often than its price says. A taker who buys the favourite side in that whole span, and who stakes enough to hold a real position, earns more than bills after Kalshi's taker fee.

## What failed in the family

- **`kalshi-fed-final-week-favourites`** bought the favourites as a taker in each market's last 7 days, with 2% of the bankroll. Its favourites won 40 of 42 times and earned +1.1% on each dollar staked after the fee. But only 43 of 420 orders filled, and the mean gross exposure was 0.17%, under the harness's least of 1%. So the harness rejected it.
- **`kalshi-fed-final-week-maker`** bid as a maker with 10% of the bankroll. Its bids filled less often (34 of 420), its favourites did no better (32 of 34), and the mean exposure was still 0.27%. Its excess over bills was negative, because each of the two losses took 10% of the bankroll.

So the maker fill was not the fix: a taker finds more counterparties in the last week. What stays unfixed is that the rule has too few days on which it can find a fill, and too small a stake when it does.

This revision changes two things:

1. **The window starts at the blackout, not 7 days before the close.** The blackout starts on the second Saturday before the meeting's first day. For a meeting on a Tuesday and a Wednesday, with the decision on the Wednesday afternoon, that is 11 days before the decision. The first decision at 00:00 UTC after the blackout starts is on the Sunday, about 10.8 days before the close. So `days_to_close` = 11. This is the span in which the mechanism says the committee has already spoken. The parent's 7 days were a round number, not the blackout. A longer window gives each market about four more days of trades in which a taker can fill.
2. **It stakes 10% of the bankroll on each market,** as `kalshi-fed-final-week-maker` did, not 2%. The parent's fills mostly bought their whole stake: it held a position on 8.6% of days, at a mean of about 2% of the bankroll on those days. At 10%, the same fills hold about 0.9% on average, and the longer window adds more. The value is the family's earlier one, so that no new stake is fitted. At a favourite's win rate near 95% and a price from 80c to 97c, 10% is under the Kelly fraction for an edge of 1c a contract.

The bands (80c to 97c), the taker fill, the series and the exit stay as in the parent.

## The mechanism

The FOMC avoids surprising markets. Its members speak in public until the blackout, and in that time they lead traders to the decision that the committee will take. During the blackout, members say nothing in public about policy, so the news about the decision mostly stops. The data released in the blackout, such as CPI, can still move the decision, but rarely by a full step of 25 bp once the committee has signalled. So from the start of the blackout, the favourite outcome is usually the one that the committee has signalled.

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win much less often than their price says, and dear ones slightly more often. The rule buys the dear side from the buyers of the long shot: the traders who pay a few cents for a surprise cut or hike in a span where the committee has no more to say.

The risk is the data released in the blackout's first days. If a CPI release in that span moves the decision, the extra days add losses, not only fills.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees, where takers lost. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other trials did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout from the second Saturday before a meeting to midnight after it. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 11 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.97, buy yes. From 0.03 to 0.20, buy no. Else nothing.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill. An unfilled order is placed again the next day.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, as in the parent, with this spec's parameters. So the unit has no rule code of its own.

## The result expected, and what refutes it

Expected: more fills than the parent's 43, a mean gross exposure of at least 1%, a win rate of the favourites near the parent's 95%, and a mean excess return over bills above 0.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the rule fills more often but its favourites win less often than the parent's, the blackout's first days carry news that the last week doesn't, and the window is too long.
