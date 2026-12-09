# Buy the favourite side of Polymarket's daily Bitcoin markets only at the weekend

Draw `draw-1209230842`: an explore draw for a weekly strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset, which has prices but no trades. So the contract replay can't fill an order on it, as `polymarket-btc-daily-favourites` and `kalshi-payrolls-base-rate` found. This unit uses the next suggestion, `POLYMARKET-BTC-DAILY`, and trades it only at the weekend, once on Saturday and once on Sunday. This thesis was written before any test of this rule.

What I read before it, and so what this thesis may have seen:

- The thesis and the result of `polymarket-btc-daily-favourites`, the same rule on every day of the week. It was rejected: the favourites won 2.9 points more often than their last price, and 213 bets were too few to show it. I didn't read its result by weekday, and its write-up doesn't give one.
- The write-up of `polymarket-btc-monday-up`, which gives the share of markets that settled Up on each weekday: 55.6% on Saturday and 58.4% on Sunday. That is the direction of the move, not whether the favourite won, but it is outcome data from the same markets.

## The claim

At 00:00 UTC on Saturday and on Sunday, the side of the day's Polymarket Bitcoin up-or-down market that costs 70c to 95c wins more often than its price says, and by more than on the other days. So buy that side on those two days only, as a taker who pays Polymarket's fee, and hold it to its resolution. The return on the money staked, after fees, is above 0.

## The mechanism

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the day before. Noon in New York is 16:00 or 17:00 UTC. At 00:00 UTC, about 7 of the market's 24 hours are gone, and Bitcoin's move in them already makes one side the favourite. The favourite loses only when Bitcoin turns back across the first noon's price in the hours that are left.

On Saturday and Sunday, all of those hours are in the weekend: from 00:00 UTC to noon New York time on the same day. On the other days they hold Europe's morning, and on most days the US stock market's open. Bitcoin trades less and moves less at the weekend, when the US spot ETFs, the CME futures and the banks' desks are shut. So the same 7-hour move leaves a smaller chance that Bitcoin turns back.

- **Who loses.** A trader who prices the hours that are left with an average day's volatility. That trader sells the favourite too cheaply at the weekend, and buys the long shot too dearly. Bettors already overpay for long shots (Snowberg and Wolfers, 2010), and the weekend's thin book has fewer professional makers to correct the price.
- **Why the price isn't arbitraged away.** The market is small. The seller of the long shot ties up 70c to 95c to earn 5c to 30c in a day, on a venue with no historical order book.
- **Why it might fail.** The market may already price the weekend's lower volatility. The weekend may be calmer in volume but not in moves. Takers lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes. The replay fills only at later trades in which a taker bought the same side, so a fill comes at a worse price on the days that the side gains. Two bets a week over about 21 months give about 180 decisions at most, and fewer bets, so a true edge of a few points may not show.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi's contracts. The source gives its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge once the take is paid.
- The weekend's lower volatility is this run's own premise, not a source's result. The test checks it on Bitcoin's own hourly prices before the series starts, as the next section says.
- `polymarket-btc-daily-favourites` is the same rule on every day. This unit keeps a subset of its days, so it is a new trial in that unit's family (`family: polymarket-btc-daily-favourites`), not a new idea.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily` (`POLYMARKET-BTC-DAILY`). Each market asks "Bitcoin up or down on December 1?" and resolves from Binance's BTC/USDT at noon New York time. The first outcome is Up.
- Decision: at 00:00 UTC on each Saturday and each Sunday (`weekdays: [5, 6]`, Python's count from Monday), for each open market that closes within `days_to_close` = 1 day. That is the market that closes on the same day, about 16 hours later. On the other five days, the rule buys nothing. Each market is bought at most once.
- Favourite: the last traded Up price before the decision. From `low` = 0.70 to `high` = 0.95, buy Up. If the Down price, rounded to the cent, is from 0.70 to 0.95, buy Down. Else buy nothing. The band is the band of `polymarket-btc-daily-favourites`, not tuned.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision. The rule trades on two days a week in place of seven, so the stake is twice the daily rule's 5%. At most one market is open at a time.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's taker fee for crypto markets is paid on each fill.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash.

## The result expected, and what refutes it

- **Premise check, before the series:** on Coinbase's BTC-USD hourly bars before 2025-03-16, the standard deviation of hourly returns from 00:00 to 16:00 UTC on Saturdays and Sundays is lower than from 00:00 to 16:00 UTC on Monday to Friday. If it is not lower, the mechanism is wrong, whatever the replay shows.
- **Expected:** the weekend favourites win more often than their mean fill price by more than the fee, the return on the money staked is above 0, and the favourites' edge (win rate less mean price) is larger than on the five weekdays.
- **Refuted:** the weekend favourites win no more often than their fill price says, or the return on the money staked is 0 or less after fees, or their edge is no larger than the weekdays'. The verdict label is not `candidate`.
