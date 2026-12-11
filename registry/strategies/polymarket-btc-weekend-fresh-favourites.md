# Buy the weekend favourite of Polymarket's daily Bitcoin market at a fresh price, within the hour

Draw `draw-1211034751`: a revise draw for a weekly strategy in the prediction markets market, on `polymarket-btc-weekend-favourites`. This unit is a new trial in that unit's family, `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). The earlier unit's result stays published. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The spec and the write-up of `polymarket-btc-weekend-favourites`. At 00:00 UTC on Saturday and Sunday, the favourites won 84.1% of 69 bets at a mean last price of 79.3c. The 68 positions made +7.4% a dollar after the fee, with a t-statistic of 1.27. It was rejected on a DSR of 0.871 (0.607 over 3 trials), and StepM doesn't reject a zero alpha.
- The write-up of `polymarket-btc-daily-final-hours-favourites`, the family's third trial. In the last three hours before noon, at a fresh price and fills within the hour, the favourites lost 2.1% a dollar on 382 positions.
- The modules of the family's members and of `polymarket-btc-daily-fair-value`, for the market's window and the fill rules.

## The claim

On Saturday and Sunday mornings in UTC, the side of the day's Polymarket Bitcoin up-or-down market that last traded at 70c to 95c in the last hour wins more often than its price says, by more than Polymarket's taker fee. So buy that side as a taker, within the hour, and hold it to its resolution. The return on the money staked, after fees, is above 0.

## What failed, and what this revision changes

The earlier unit's write-up names two weaknesses. This revision addresses both, and keeps its premise, its band and its stake.

- **The price at the decision was stale.** At 00:00 UTC, the rule read the last traded Up price, however old. On a thin weekend book, that trade can be hours old, so the favourite was chosen from a price that the market no longer showed. Here the rule reads only a last trade at most `fresh` = 1 hour old.
- **The fill came hours later.** A daily decision fills at later trades up to a day after it. So the fill came at a worse price on the days that the side gained, at a time when fewer hours were left. Here the rule is hourly. An order fills only at trades within the hour after its decision.
- **The sample was small.** A market with no fresh trade at 00:00 UTC was not bought. Here the rule decides each hour of the morning, so it can buy such a market at its first fresh trade in the band. So it should place more bets than the earlier unit's 68, though fewer than one a day.

## The mechanism

The mechanism is the earlier unit's. Each market asks whether Bitcoin's price at noon New York time (16:00 or 17:00 UTC) is above its price at noon the day before. On Saturday and Sunday, all of the hours from 00:00 UTC to that noon are in the weekend, when the US spot ETFs, the CME futures and the banks' desks are shut, and Bitcoin moves less. On Coinbase's BTC-USD from 2018 to 2025-03-15, the move from 00:00 to 16:00 UTC had a standard deviation of 2.19% on Saturdays and Sundays, and 3.12% on the other days (the earlier unit's premise check). So a favourite at the weekend is less likely to lose than an average day's volatility says.

- **Who loses.** A trader who prices the hours that are left with an average day's volatility, and the buyer of the long shot. Bettors overpay for long shots (Snowberg and Wolfers, 2010).
- **Why it might fail.** The earlier unit's edge may be its stale prices, not the weekend: a favourite read from an hours-old trade may have gained since, and its later fill then cost more, which would make the edge smaller here, not larger. The family's final-hours trial lost money at fresh prices and fills within the hour. Takers lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes. Page and Clemen (2013) expect the bias to shrink as the close comes near, and this rule buys some markets later in the morning than 00:00 UTC.

## The sources

- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi. The source gives its sample end as April 2025 and its text as September 2025, with no day for either. So the spec gives no `source` dates.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: the bias is small near expiry.
- `polymarket-btc-weekend-favourites`, which this revises, and the family's other two members.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily` (`POLYMARKET-BTC-DAILY`). The first outcome is Up.
- Decision: each hour on Saturday and Sunday in UTC (`from_weekday` = 5, Saturday, and each later day of the week, in Python's count from Monday at 0). A market is read from 1 hour after its first noon to `before` = 4 hours before its second noon, that is, to 12:00 UTC in summer time and 13:00 UTC in winter time. So every hour from the decision to the close is in the weekend, and the decisions stay out of the last three hours that the final-hours trial tested. On the other five days, the rule buys nothing.
- Price: the last traded Up price, which must be at most `fresh` = 1 hour old.
- Favourite: from `low` = 0.70 to `high` = 0.95, buy Up. If the Down price, rounded to the cent, is from 0.70 to 0.95, buy Down. Else buy nothing. The band is the family's, and is not tuned.
- Stake: `stake` = 10% of the bankroll per market, as in the earlier unit. The replay buys a market at most once, so the rule buys at the first hour at which a fresh price is in the band. An order that doesn't fill is offered again at the next hour.
- Fill: as a taker, within the hour, only at later trades in which a taker bought the same side, with Polymarket's taker fee for crypto markets from the date it began.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash. Idle cash earns the bill rate.

## The result expected, and what refutes it

- **Expected:** more positions than the earlier unit's 68, whose fills are closer to the price at the decision. The favourites win more often than their mean fill price by more than the fee, so the return on the money staked is above 0.
- **Refuted:** the favourites win no more often than their fill price says, or the return a dollar staked is 0 or less after fees. Then the earlier unit's +7.4% a dollar came from its stale prices or from chance, not from the weekend. A verdict that is not `candidate` with a positive return a dollar doesn't refute the claim, but it means the claim is not shown.
