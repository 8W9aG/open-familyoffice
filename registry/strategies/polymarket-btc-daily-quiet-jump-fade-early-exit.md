# Fade a quiet-hour jump in Polymarket's daily Bitcoin market, and sell three hours later

Draw `draw-1227063549`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-quiet-jump-fade`, and it is the second trial of that family. This thesis was written before any test of it.

What was known when it was written: the earlier unit's full write-up and record, and the summaries of the other Polymarket Bitcoin units. No price path after a jump was read, and no holding period was tried.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, a move of the Up price of 10c or more over 3 hours in which Bitcoin barely moved is an overreaction, and most of it comes back within hours. So the side that fell, bought as a taker and sold three hours later, earns more than the bill rate after Polymarket's fee on both trades.

## What failed in the earlier unit, and what changes

The earlier unit bought the same side in the same hours, and held each contract to its payout. It was rejected with a Sharpe ratio of +0.55 and a drawdown of 30.6%. Its deflated Sharpe ratio was 0.766, and StepM didn't reject a zero alpha. The median position lost its whole cost, and the gain of 2025 turned into a loss in 2026.

Its mechanism is that a price goes too far for some hours. But its position was a bet on where Bitcoin is at the next noon. After the price comes back, the rest of the hold is a fair bet on Bitcoin, with a payout of 0 or 1. That bet adds no expected return and nearly all of the variance. With about 400 positions, that variance hides an edge of a few cents.

This unit changes one thing: it sells each position three hours after it was bought. Three hours is the span over which the rule measures the jump, so a jump gets as long to come back as it had to form. The entry rule and every other parameter stay as they were.

## The mechanism

A large taker order, or a run of them, walks a thin book. Bitcoin didn't move, so the order brought no news from Bitcoin's price. Makers refill the book near the value that Bitcoin's price gives, and the price comes back. The losers are the takers who pushed the price. The buyer of the side that fell is paid for supplying the other side of their trade.

It may fail for these reasons, known before this test:

- **Two crossings in place of one.** A payout costs no fee and no spread. A sale before it pays the taker's fee again, and it gets a bid. The round trip may cost more than the part of the jump that comes back.
- **The entry may be late.** The fill is a later taker trade on the side bought, which may come after the price came back.
- **The jump may be information.** Coinbase's hourly closes miss a move inside the hour. `polymarket-btc-daily-fair-value` found the market's price a better chance than a model from Bitcoin's price.
- **The earlier gain may have come from the payouts.** If the price drifts back only by the next noon, an exit at three hours sells too early.

## The sources

- Dujava (2026), Quantpedia, "Exploiting mean-reversion in decentralized prediction markets" (`docs/literature/polymarket-mean-reversion.md`). It buys a dip in three Polymarket contracts and sells after a fixed number of days, not at the payout. Most of its gain goes at a cost of 0.1% a trade. This unit takes the fixed-time exit from it, at another horizon and with another entry. So the spec has no `source`, and no after-the-source split is made.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market" (`docs/literature/kalshi-makers-takers.md`). Takers lose much more than makers. This unit is a taker twice, which counts against it.
- Bixhili (2026) (`docs/literature/kalshi-contract-efficiency.md`). Naive contrarian rules on Kalshi lose.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`, as of 2026-12-15) has no edge to or from `POLYMARKET-BTC-DAILY`, and `docs/tickers/` has no report on it. The thesis uses no edge.

## The rule

Each hour `at`, from 3 hours after a market's first noon to 1 hour before its second noon:

1. Bitcoin is quiet when the size of its log move over the last 3 hours is at most 0.5 × σ × √3. σ² is the mean squared hourly log return of the last 168 hours, from Coinbase's hourly closes as known at `at`. Otherwise the rule does nothing.
2. The market's last trade must be in the last hour. The price before is its last trade strictly before 1 hour before `at`, and it must be in the last 3 hours.
3. When the Up price rose by 10c or more, buy Down. When it fell by 10c or more, buy Up. Buy only a side priced from 15c to 85c, with 5% of the bankroll, as a taker within the hour. A market is bought at most once.
4. **New:** three hours after the order's last fill (`exit_hours: 3`), sell the position as a taker. The replay sells at later trades in which a taker sold the same side, and tries again each hour until the position is sold. What isn't sold by the market's close is held to its payout.

The benchmark is cash. No other holding period is tried.

## Expected result, and what refutes it

Expected: a much smaller spread of position returns than the earlier unit's, a drawdown well under its 30.6%, and a small positive mean return on each dollar staked after both fees. The verdict is more likely rejected than not, because the fee and the spread are paid twice.

Refuted if the return on each dollar staked, after fees, is at or below 0, or the bankroll earns at or below bills. If the variance falls and the return on each dollar falls to 0 or below with it, then quiet-hour jumps don't come back within three hours by more than the cost of a round trip.
