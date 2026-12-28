# Buy the favourite of Polymarket's daily Bitcoin market on any day, only when it was already the favourite three hours before

Draw `draw-1228204635`: a revise draw for an hourly strategy in the prediction markets market, on `polymarket-btc-weekend-settled-favourites`. This unit is a new trial in that unit's family, `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). The earlier unit's result stays published. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The spec, the module and the write-up of `polymarket-btc-weekend-settled-favourites`. Its 130 weekend positions made +4.5% a dollar after the fee, with a t-statistic of 1.13.
- The results of `polymarket-btc-daily-favourites`: 213 favourites at 00:00 UTC on every day of the week made +4.4% a dollar, with a t-statistic of 1.21.
- The results of `polymarket-btc-daily-final-hours-favourites`: 382 favourites in the last three hours made -2.1% a dollar.
- The one-line results of the family's other members. Each was rejected.

No write-up of the family splits its positions into weekdays and weekends. So I have not seen how a settled favourite does on a weekday. But the 213 positions at 00:00 UTC include weekdays, and their mean is above 0.

## The claim

On any day of the week, the side of Polymarket's daily Bitcoin up-or-down market that is a favourite at 70c to 95c now, at a price from the last hour, and was also a favourite in that band three hours before, wins more often than its price says, by more than the taker fee. The return on the money staked, after fees, is above 0, on Monday to Friday as well as at the weekend.

## What failed, and what this revision changes

The earlier unit failed two checks, the deflated Sharpe ratio and StepM. Both failed because 130 positions are too few to separate +4.5% a dollar from 0. Its write-up says that a t-statistic of 2 needs about three times the sample.

The earlier unit had two conditions: the weekend, and a price that had held. The condition that held the price is about how traders in this market overreact, and nothing in it needs a weekend. So this revision drops the weekend condition (`from_weekday` = 0 in place of 5) and keeps the settled one. That gives about three and a half times the days. It also makes a fair test: the weekday positions are ones that the settled rule has never bought.

One size changes with it. The stake is 5% of the bankroll in place of 10%, as in each member of the family that trades on every day. The rule can hold two markets at a time and trades on more days, so 10% would risk a much larger drawdown. The stake doesn't change which markets the rule buys. The band, the fresh price, the 3 hours and the last hour of the window are the earlier unit's, with no tuning.

## The mechanism

- **The settled price.** A price that has just moved into the band can hold an overreaction by the takers who moved it. A favourite that has held for three hours is priced by traders who have had time to see the move.
- **Who loses.** The buyer of the long shot. Bettors overpay for long shots (Snowberg and Wolfers, 2010), and Bürgi, Deng and Whelan (2025) find the same bias on Kalshi.
- **Why it might fail.** On a weekday, Bitcoin moves more, and the US releases at 08:30 New York time come after the rule's last decision and before the market's noon. If traders price a weekday as if it were as quiet as the last three hours, the favourite is too dear. Then the weekend condition was the one that mattered. Takers lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes. The earlier unit's gain may also be chance.

## The sources

- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`. The source gives its sample end as April 2025 and its text as September 2025, with no day for either. So the spec gives no `source` dates.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: the bias is small near expiry.
- `polymarket-btc-weekend-settled-favourites`, which this revises, and the family's other members.

## What the dependency graph says

The earlier unit's write-up reports no edge to or from `POLYMARKET-BTC-DAILY` in the graph, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily` (`POLYMARKET-BTC-DAILY`). The first outcome is Up.
- Decision: each hour of each day in UTC (`from_weekday` = 0). A market is read from 1 hour after its first noon in New York to `before` = 4 hours before its second noon.
- Price now: the last traded Up price, at most `fresh` = 1 hour old.
- Price before: the last traded Up price at or before `settled` = 3 hours before the decision. There must be one.
- Favourite: the side whose price is from `low` = 0.70 to `high` = 0.95 now. The price before must choose the same side in the same band. Else buy nothing.
- Stake: `stake` = 5% of the bankroll per market, at most once per market. An order that doesn't fill is offered again at the next hour.
- Fill: as a taker, within the hour, only at later trades in which a taker bought the same side, with Polymarket's taker fee for crypto markets from the date it began.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash. Idle cash earns the bill rate.

## The result expected, and what refutes it

- **Expected:** 350 to 500 positions, with a return a dollar above 0 after fees both on all days and on the decisions made from Monday to Friday in UTC. The weekday return is smaller than the weekend's.
- **Refuted:** the decisions made from Monday to Friday return 0 or less a dollar after fees. Then the settled price is not enough without the weekend. If the weekday return is above 0 but its t-statistic is under 2, the claim is not refuted and not shown.
