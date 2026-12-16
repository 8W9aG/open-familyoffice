# Buy the weekend favourite of Polymarket's daily Bitcoin market at a fresh price, within the hour

Draw `draw-1211034751`: a revise draw for a weekly strategy in the prediction markets market, on `polymarket-btc-weekend-favourites`. This unit is a new trial in that unit's family, `polymarket-btc-daily-favourites` (`family: polymarket-btc-daily-favourites`). The earlier unit's result stays published. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The spec and the write-up of `polymarket-btc-weekend-favourites`. At 00:00 UTC on Saturday and Sunday, the favourites won 84.1% of 69 bets at a mean last price of 79.3c. The 68 positions made +7.4% a dollar after the fee, with a t-statistic of 1.27. It was rejected on a DSR of 0.871 (0.607 over 3 trials), and StepM doesn't reject a zero alpha.
- The write-up of `polymarket-btc-daily-final-hours-favourites`, the family's third trial. In the last three hours before noon, at a fresh price and fills within the hour, the favourites lost 2.1% a dollar on 382 positions.
- The modules of the family's members and of `polymarket-btc-daily-fair-value`, for the market's window and the fill rules.

## In brief

- **Claim:** On Saturday and Sunday, the favourite of Polymarket's daily Bitcoin market at a price from the last hour wins more often than that price says.
- **Rule:** Each weekend hour, buy a side that last traded at 70c to 95c in the last hour, up to 4 hours before noon, with 10% of the bankroll, as a taker, and hold it.
- **Result:** Sharpe +0.56 and +16.0% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 25.0%; rejected.

## The claim

On Saturday and Sunday in UTC, the side of the day's Polymarket Bitcoin up-or-down market that last traded at 70c to 95c in the last hour wins more often than its price says, by more than Polymarket's taker fee. So buy that side as a taker, within the hour, and hold it to its resolution. The return on the money staked, after fees, is above 0.

## What failed, and what this revision changes

The earlier unit's write-up names two weaknesses. This revision addresses both, and keeps its premise, its band and its stake.

- **The price at the decision was stale.** At 00:00 UTC, the rule read the last traded Up price, however old. On a thin weekend book, that trade can be hours old, so the favourite was chosen from a price that the market no longer showed. Here the rule reads only a last trade at most `fresh` = 1 hour old.
- **The fill came hours later.** A daily decision fills at later trades up to a day after it. So the fill came at a worse price on the days that the side gained, at a time when fewer hours were left. Here the rule is hourly. An order fills only at trades within the hour after its decision.
- **The sample was small.** A market with no fresh trade at 00:00 UTC was not bought. Here the rule decides each hour of Saturday and Sunday, so it can buy such a market at its first fresh trade in the band. So it should place more bets than the earlier unit's 68, though fewer than one a day.

## The mechanism

The mechanism is the earlier unit's. Each market asks whether Bitcoin's price at noon New York time (16:00 or 17:00 UTC) is above its price at noon the day before. On Saturday and Sunday, all of the hours from 00:00 UTC to that noon are in the weekend, when the US spot ETFs, the CME futures and the banks' desks are shut, and Bitcoin moves less. On Coinbase's BTC-USD from 2018 to 2025-03-15, the move from 00:00 to 16:00 UTC had a standard deviation of 2.19% on Saturdays and Sundays, and 3.12% on the other days (the earlier unit's premise check). So a favourite at the weekend is less likely to lose than an average day's volatility says.

- **Who loses.** A trader who prices the hours that are left with an average day's volatility, and the buyer of the long shot. Bettors overpay for long shots (Snowberg and Wolfers, 2010).
- **Why it might fail.** The earlier unit's edge may be its stale prices, not the weekend: a favourite read from an hours-old trade may have gained since, and its later fill then cost more, which would make the edge smaller here, not larger. The family's final-hours trial lost money at fresh prices and fills within the hour. Takers lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes. Page and Clemen (2013) expect the bias to shrink as the close comes near, and this rule buys some markets later than 00:00 UTC.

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

## The test

The thesis above was committed before any test. One later change fixes its wording, not its rule: the claim said "Saturday and Sunday mornings", but the exact rule also buys Sunday's market on Saturday afternoon and evening, after Saturday's noon. The words now say Saturday and Sunday.

`uv run python scripts/backtest.py polymarket-btc-weekend-fresh-favourites` replayed the rule on the 631 days from 2025-03-16 to 2026-12-06. It is the fourth trial of the family `polymarket-btc-daily-favourites`, so `--family` reran the other three members, so that each record counts 4 trials. Their verdicts didn't change. The rule gave 1,199 orders, because an order that doesn't fill is offered again at the next hour, and 189 markets filled. The fees were 0.34% of the starting capital.

## The result

The verdict is **rejected**. The bankroll made 16.0% a year, against bills' 4.0% a year, with a Sharpe of +0.56, a Sortino of +0.66 and a drawdown of 25.0%. Three checks failed:

- **Deflated Sharpe ratio:** 0.407, under the level of 0.95, over 4 trials.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.
- **Position:** the mean gross exposure is 0.19%, under the least of 1%. As for the family's other members, each position opens and settles between two marks at 00:00 UTC, so the check sees few of them.

The thesis is refuted. From the replay's own fills, with a scratch script that records each position:

| | Positions | Mean fill | Won | Return a dollar | t | Bootstrap 95% |
|---|---|---|---|---|---|---|
| This unit, all | 189 | 77.4c | 77.2% | -0.5% | -0.13 | -8.5% to +7.4% |
| Bought at 00:00 UTC | 60 | 79.9c | 83.3% | +4.3% | 0.69 | -8.7% to +16.1% |
| Bought from 01:00 to 11:59 UTC | 85 | 76.4c | 70.6% | -7.9% | | |
| Bought from 12:00 to 16:59 UTC | 5 | 75.2c | 60.0% | -18.4% | | |
| Sunday's market, bought on Saturday from 17:00 UTC | 39 | 76.3c | 84.6% | +10.3% | 1.31 | -6.1% to +23.8% |
| The weekend unit, all | 68 | 79.5c | 85.3% | +7.4% | 1.27 | -4.4% to +17.9% |

The favourites won 77.2% of the time at a mean fill of 77.4c, so they won no more often than their price said, and the mean return a dollar was below 0 after the fee. The revision did what it was meant to do to the sample: it bought 189 markets in place of 68. But the 90 markets bought after 00:00 UTC on the day of their close lost money: the 85 bought from 01:00 to 11:59 UTC won only 70.6% of the time at 76.4c. The rule bought each market at the first fresh price in the band, so a market that a move pushed into the band later in the morning was bought just after that move. The 39 Sunday markets bought on Saturday evening did well, but that split was found after the test, and 39 positions show nothing.

The bankroll still made money because the fills had very different sizes. A fill takes only the size of the trades in the hour, so its cost was from USD 26 to USD 13,847, with a median of USD 3,004. The weekend unit's fills, over a day, had a median of USD 12,966. Weighted by cost, the return a dollar was +2.5%, in place of the mean's -0.5%. That depends on which markets had more trades in the hour, which the rule doesn't choose. So it is not evidence for the claim.

The earlier unit's +7.4% a dollar is not shown here. The bets at 00:00 UTC, the earlier unit's time, made +4.3% a dollar on 60 positions, at a fresh price and filled within the hour. So the fill rule didn't make that result, but a sample of 60 can't separate +4% from 0.

The source has no sample end, so the spec has no `source`, and there is no after-the-source check.

## What it had to do without

- **The quote at the decision.** There is still no historical order book. A fresh last trade is closer to the quote than an old one, but it is still a trade, and a fill takes only the size of the trades in the hour after the decision.
- **A longer sample.** The series starts in March 2025, so it has about 90 weekends.

The `wanted` entry in the spec gives the data that would help. No new source was cited, so no literature issue was opened. Each source is already in `docs/literature/`.

## Note, 2026-12-17 (draw-1216210735)

`polymarket-btc-weekend-settled-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.205 against the level 0.95, over 7 trial(s). The verdict stays rejected.
