# Buy the favourite of Polymarket's daily Bitcoin market on any day, only when it was already the favourite three hours before

Draw `draw-1228204635`: a revise draw for an hourly strategy in the prediction markets market, on `polymarket-btc-weekend-settled-favourites`. This unit is a new trial in that unit's family, `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). The earlier unit's result stays published. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The spec, the module and the write-up of `polymarket-btc-weekend-settled-favourites`. Its 130 weekend positions made +4.5% a dollar after the fee, with a t-statistic of 1.13.
- The results of `polymarket-btc-daily-favourites`: 213 favourites at 00:00 UTC on every day of the week made +4.4% a dollar, with a t-statistic of 1.21.
- The results of `polymarket-btc-daily-final-hours-favourites`: 382 favourites in the last three hours made -2.1% a dollar.
- The one-line results of the family's other members. Each was rejected.

No write-up of the family splits its positions into weekdays and weekends. So I have not seen how a settled favourite does on a weekday. But the 213 positions at 00:00 UTC include weekdays, and their mean is above 0.

## In brief

- **Claim:** On any day of the week, a Polymarket daily Bitcoin favourite that has held for three hours wins more often than its price says.
- **Rule:** Each hour, buy a side at 70c to 95c now and three hours before, with 5% of the bankroll, as a taker, and hold it.
- **Result:** Sharpe +1.00 and +24.5% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 16.3%; rejected.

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

## The test

The thesis above was committed before any test, and no parameter changed after it. `uv run python scripts/backtest.py polymarket-btc-daily-settled-favourites` replayed the rule on the 653 days from 2025-03-16 to 2026-12-28. The local copy of Polymarket's data ended on 3 December, so the run read a fresh copy of this series from the Volume, with trades and payouts to 28 December.

It is the eighth trial of the family `polymarket-btc-daily-favourites`. The other seven members were rerun at their own run times, so that each record counts 8 trials. The rule gave 2,748 orders, because an order that doesn't fill is offered again at the next hour, and 491 markets filled. The fees were 1.07% of the starting capital. The rule's code is the earlier unit's `step`, with `from_weekday` = 0.

## The result

The verdict is **rejected**. The bankroll made 24.5% a year, against bills' 4.0% a year, with a Sharpe of +1.00, a Sortino of +1.19 and a drawdown of 16.3%. These figures are net of costs and before UK tax. The drawdown and position checks passed. Three checks failed:

- **Deflated Sharpe ratio:** 0.369, under the level of 0.95, over 8 trials.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.
- **Excess after costs and tax:** the monthly Sharpe ratio's gap over bills has a one-sided p of 0.179 over 22 months, over the level of 10%.

A scratch script ran the harness's `event_replay.replay` again, and read each settled position's return on its cost. It sorts positions by the UTC day of the decision that filled. It gives idle cash no interest, so its stakes differ a little from the record's:

| | Positions | Won | Mean cost, with fee | Return a dollar | t | Bootstrap 95% |
|---|---|---|---|---|---|---|
| All | 491 | 82.5% | 81.9c | +0.7% | 0.35 | -3.6% to +4.9% |
| **Decided Monday to Friday** | 384 | 81.0% | 82.0c | **-1.3%** | -0.52 | -6.3% to +3.5% |
| Decided Saturday or Sunday | 107 | 87.9% | 81.3c | +8.1% | 2.00 | -0.1% to +15.7% |
| At 00:00 UTC | 30 | 90.0% | 80.6c | +12.4% | 1.69 | -3.2% to +25.0% |
| From 01:00 to 11:59 UTC | 319 | 82.1% | 82.0c | -0.1% | -0.03 | -5.5% to +5.0% |
| From 12:00 UTC | 142 | 81.7% | 81.8c | +0.2% | 0.04 | -8.2% to +7.8% |

That mean counts each position the same. But an order fills only at later trades, so half of the positions cost under $2,300, and one quarter cost under $770. Weighted by the money in each position, the return a dollar staked is:

| | Money staked | Profit | Return a dollar | t | Bootstrap 95% |
|---|---|---|---|---|---|
| All | $1,370,026 | +$37,908 | +2.8% | 1.13 | -2.3% to +7.4% |
| **Decided Monday to Friday** | $1,062,977 | -$5,411 | **-0.5%** | -0.17 | -6.5% to +5.1% |
| Decided Saturday or Sunday | $307,049 | +$43,319 | +14.1% | 4.20 | +7.0% to +20.0% |

**The thesis is refuted.** Its test was the return of the decisions made from Monday to Friday. That return is below 0 after fees on both measures: -1.3% a position and -0.5% weighted by money. A weekday favourite that held for three hours won about as often as its price says. So the settled price is not enough without the weekend.

The other expected results came. The 491 positions are in the range of 350 to 500, and the weekday return is under the weekend's.

**All of the profit came from the weekend.** The bankroll made 24.5% a year because the weekend positions earned $43,319 and the weekday ones lost $5,411. The earlier unit already holds that weekend profit.

**The weekend rows are not new evidence.** Under the same conditions, the earlier unit bought in the same weekends. So its t-statistic of 4.20 is not a test on fresh data. I also chose the weighting by money after I saw the first table. The gap between the weekend and the weekday agrees with the earlier unit's thesis that traders misprice the quiet weekend. It doesn't prove it, over 8 trials of the family.

The spec has no `source` dates, so there is no after-the-source check.

## What it had to do without

- **The quote at the decision, and three hours before.** There is no historical order book here, so both prices are last trades. The `wanted` entry in the spec names it.
- **A longer sample.** The weekday interval still holds small gains, up to +3.5% a position. So a small weekday edge is possible, but this sample shows none.

I opened no literature issue, because the thesis cites no new source. Each one is already in `docs/literature/`.

## Note, 2026-12-29 (draw-1229134641)

`polymarket-btc-daily-volume-surge-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.373 against the level 0.95, over 9 trial(s). The verdict stays rejected. The new unit runs this unit's rule only in an hour when Bitcoin trades at least twice its usual volume. Its 174 positions made -0.1% a dollar staked, against +2.8% here, so heavy trading didn't make the favourite cheaper.
