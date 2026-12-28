# Buy the weekend favourite of Polymarket's daily Bitcoin market only when it was already the favourite three hours before

Draw `draw-1216210735`: a revise draw for an hourly strategy in the prediction markets market, on `polymarket-btc-weekend-fresh-favourites`. This unit is a new trial in that unit's family, `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). The earlier unit's result stays published. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The spec, the module and the write-up of `polymarket-btc-weekend-fresh-favourites`. It bought 189 weekend favourites at a fresh price, and they made -0.5% a dollar after the fee. The 60 bought at 00:00 UTC made +4.3% a dollar. The 85 bought from 01:00 to 11:59 UTC made -7.9% a dollar: those were mostly markets that a move had just pushed into the band.
- The write-up of `polymarket-btc-weekend-favourites`: +7.4% a dollar on 68 positions at 00:00 UTC, at a stale price.
- The one-line results of the family's other members, `polymarket-btc-daily-favourites`, `polymarket-btc-daily-final-hours-favourites`, `polymarket-btc-release-day-underdogs` and `polymarket-btc-daily-news-surge-favourites`. Each was rejected.

## In brief

- **Claim:** At the weekend, a Polymarket daily Bitcoin favourite that has held for three hours wins more often than its price says.
- **Rule:** Each weekend hour, buy a side at 70c to 95c now and three hours before, with 10% of the bankroll, as a taker, and hold it.
- **Result:** Sharpe +1.84 and +33.8% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 10.0%; rejected.

## The claim

On Saturday and Sunday in UTC, the side of the day's Polymarket Bitcoin up-or-down market that is a favourite at 70c to 95c now, at a price from the last hour, and was also a favourite in that band three hours before, wins more often than its price says, by more than Polymarket's taker fee. So buy that side as a taker, within the hour, and hold it to its resolution. The return on the money staked, after fees, is above 0.

## What failed, and what this revision changes

The earlier unit bought each market at the first hour at which a fresh price was in the band. So a market that was near 50c at midnight, and that a move of Bitcoin pushed into the band later in the morning, was bought in the hour just after that move. Those buys lost money: the 85 positions bought from 01:00 to 11:59 UTC won 70.6% of the time at a mean fill of 76.4c. A price that has just moved is the price that is most likely to be an overreaction by the takers who moved it, and a taker who buys it then pays the top of that move.

This revision keeps the earlier unit's window, fresh price, band, stake and fill. It adds one condition: the last trade at or before `settled` = 3 hours before the decision must also give the same side in the band. So the rule buys a favourite that has held, not one that has just arrived. A market that was a favourite at midnight and is still one at a later hour can be bought then; a market that moved into the band in the last three hours cannot, until it has held there for three hours.

The 3 hours is not tuned. It is the length of the last part of the day that the family's final-hours trial tested, and it is long enough that a move inside one hour can't satisfy the condition.

## The mechanism

The mechanism is the earlier unit's, with one addition.

- **The weekend.** Each market asks whether Bitcoin's price at noon New York time (16:00 or 17:00 UTC) is above its price at noon the day before. At the weekend, the US spot ETFs, the CME futures and the banks' desks are shut, and Bitcoin moves less: on Coinbase's BTC-USD from 2018 to 2025-03-15, the move from 00:00 to 16:00 UTC had a standard deviation of 2.19% on Saturdays and Sundays, and 3.12% on the other days (the weekend unit's premise check). So a favourite at the weekend is less likely to lose than an average day's volatility says.
- **The settled price.** A favourite that has held its price for three hours is priced by traders who have had time to see the move, not by the takers who made it. So its price is less likely to hold an overreaction, and its fill less likely to pay for one.
- **Who loses.** A trader who prices the hours that are left with an average day's volatility, and the buyer of the long shot. Bettors overpay for long shots (Snowberg and Wolfers, 2010).
- **Why it might fail.** The earlier unit's split by hour was found after its test, and its 85 positions may show only chance. A favourite that has held for three hours may have no more edge than one that has just arrived. Takers lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes. Page and Clemen (2013) expect the bias to shrink as the close comes near. The condition also cuts the sample, which is already small.

## The sources

- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi, and the losses of takers. The source gives its sample end as April 2025 and its text as September 2025, with no day for either. So the spec gives no `source` dates.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: the bias is small near expiry.
- `polymarket-btc-weekend-fresh-favourites`, which this revises, and the family's other members.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily` (`POLYMARKET-BTC-DAILY`). The first outcome is Up.
- Decision: each hour on Saturday and Sunday in UTC (`from_weekday` = 5). A market is read from 1 hour after its first noon to `before` = 4 hours before its second noon, as in the earlier unit.
- Price now: the last traded Up price, which must be at most `fresh` = 1 hour old.
- Price before: the last traded Up price at or before `settled` = 3 hours before the decision. There must be one.
- Favourite: the side that `kalshi_macro_favourites.side` chooses from the price now, in the band from `low` = 0.70 to `high` = 0.95 (Up when the Up price is in the band; Down when the Down price, rounded to the cent, is in it). The price before must choose the same side in the same band. Else buy nothing.
- Stake: `stake` = 10% of the bankroll per market. The replay buys a market at most once, so the rule buys at the first hour at which both conditions hold. An order that doesn't fill is offered again at the next hour.
- Fill: as a taker, within the hour, only at later trades in which a taker bought the same side, with Polymarket's taker fee for crypto markets from the date it began.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash. Idle cash earns the bill rate.

## The result expected, and what refutes it

- **Expected:** fewer positions than the earlier unit's 189, but more than the 60 it bought at 00:00 UTC. The favourites win more often than their mean fill price by more than the fee, so the return a dollar staked is above 0, and above the earlier unit's -0.5%.
- **Refuted:** the return a dollar staked is 0 or less after fees, or no better than the earlier unit's. Then the losses of the earlier unit's morning buys were not from chasing a move, or the weekend favourite has no edge at a fresh price at all. A verdict that is not `candidate` with a positive return a dollar doesn't refute the claim, but it means the claim is not shown.

## The test

The thesis above was committed before any test. `uv run python scripts/backtest.py polymarket-btc-weekend-settled-favourites` replayed the rule on the 630 days from 2025-03-16 to 2026-12-05. It is the seventh trial of the family `polymarket-btc-daily-favourites`, so `--family` reran the other six members, so that each record counts 7 trials. Their verdicts didn't change. The rule gave 730 orders, because an order that doesn't fill is offered again at the next hour, and 130 markets filled. The fees were 0.43% of the starting capital.

## The result

The verdict is **rejected**. The bankroll made 34.2% a year, against bills' 4.0% a year, with a Sharpe of +1.85, a Sortino of +2.77 and a drawdown of 10.0%. The checks of the excess after costs and tax, the drawdown and the position passed. Two checks failed:

- **Deflated Sharpe ratio:** 0.717, under the level of 0.95, over 7 trials.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.

From the replay's own positions, with a scratch script that replays the rule with the harness's `event_replay.replay` and reads each settled position's return on its cost:

| | Positions | Won | Return a dollar | t | Bootstrap 95% |
|---|---|---|---|---|---|
| This unit | 130 | 85.4% | +4.5% | 1.13 | -3.6% to +11.9% |
| `polymarket-btc-weekend-fresh-favourites`, the same script | 189 | 77.2% | -0.6% | -0.14 | -8.5% to +7.3% |

Of the 130 markets, the rule first ordered 28 at 00:00 UTC, 81 from 01:00 to 11:59 UTC, and 21 from 12:00 UTC, which are Sunday's markets bought on Saturday.

The thesis held in its direction but is not shown. The condition did what it was meant to do: it left out 59 of the earlier unit's markets, and the favourites that were left won 85.4% of the time in place of 77.2%. The return a dollar after the fee rose from -0.6% to +4.5%, and the drawdown fell from 25.0% to 10.0%. Both of the expected results came: there are fewer positions than 189 and more than 60, and the return a dollar is above 0 and above the earlier unit's. But 130 positions can't separate +4.5% from 0: the t-statistic is 1.13, and the bootstrap interval holds 0. Over 7 trials of the family, the DSR is 0.717.

The Sharpe of +1.85 overstates the evidence. Each bet is 10% of the bankroll and the bankroll holds cash at the bill rate on most days, so the daily returns are a few large binary payouts on top of a near-constant bill return. The bets themselves carry the t-statistic of 1.13.

The source has no sample end, so the spec has no `source`, and there is no after-the-source check.

## What it had to do without

- **The quote at the decision, and three hours before.** There is no historical order book. Both prices are last trades, and the earlier one can be old on a thin weekend book.
- **A longer sample.** The series starts in March 2025, so it has about 90 weekends. At this rate of about 1.5 positions a weekend, a t-statistic of 2 at the same mean return would need about three times the sample.

The `wanted` entry in the spec gives the data that would help. No new source was cited, so no literature issue was opened. Each source is already in `docs/literature/`.

## Note, 2026-12-29 (draw-1228204635)

`polymarket-btc-daily-settled-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.722 against the level 0.95, over 8 trial(s). The verdict stays rejected. The new unit runs the same rule on every day of the week. Its positions decided from Monday to Friday lost 1.3% a dollar, so the settled price alone has no edge on weekdays.
