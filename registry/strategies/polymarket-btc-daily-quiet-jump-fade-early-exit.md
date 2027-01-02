# Fade a quiet-hour jump in Polymarket's daily Bitcoin market, and sell three hours later

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1227063549`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-quiet-jump-fade`, and it is the second trial of that family. This thesis was written before any test of it.

What was known when it was written: the earlier unit's full write-up and record, and the summaries of the other Polymarket Bitcoin units. No price path after a jump was read, and no holding period was tried.

## In brief

- **Claim:** A 10c jump in Polymarket's daily Bitcoin market while Bitcoin barely moved comes back within hours.
- **Rule:** Each hour, when Bitcoin barely moved in 3 hours, buy the side that fell 10c or more, at 15c to 85c, with 5% of the bankroll, and sell it 3 hours later.
- **Result:** Sharpe +0.55 and +15.7% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 31.6%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-quiet-jump-fade-early-exit --family`, with the parameters above, on contracts refreshed from the Volume on 2026-12-27. It ran this unit and the earlier one, so that each record counts the family's 2 trials. The earlier unit stays rejected. The contract replay decides each hour, fills each order as a taker at later trades on its side within the hour, and charges Polymarket's fee on each purchase and each sale. Idle cash earns the three-month bill rate.

The figures for each position come from a rerun of the same replay in a scratch script, which grouped the fills, the sales and the payout of each market. Its total result equals the replay's own payoffs for both units.

## The result

**Rejected**, from 2025-03-16 to 2026-12-27 (652 days), in `backtests/polymarket-btc-daily-quiet-jump-fade-early-exit.json`. The returns are net of costs and before UK tax:

| Measure | This unit | The earlier unit, same run |
| --- | --- | --- |
| Return a year | +15.7% | +17.3% |
| Volatility a year | 26.0% | 35.2% |
| Sharpe ratio | +0.55 | +0.53 |
| Sortino ratio | +0.94 | +0.86 |
| Maximum drawdown | 31.6% | 30.6% |
| Deflated Sharpe ratio (2 trials) | 0.767 | 0.758 |
| Positions | 412 | 412 |
| Net result on each dollar staked | +2.9% ($21,705 on $751,983) | +2.9% ($23,312 on $806,117) |
| Mean return of a position on its cost | −0.1% (t = −0.03) | −2.9% (t = −0.45) |
| Bootstrap 95% interval of that mean | −6.3% to +6.3% | −14.9% to +9.5% |
| Standard deviation of a position's return | 67% | 129% |
| Median return of a position | +0.6% | −100% |
| Net result of 2025's positions, and of 2026's | +$8,863, and +$12,842 | +$44,294, and −$20,982 |
| Fees, as a share of the starting capital | 2.33% | 1.55% |

Three checks fail:

- **The deflated Sharpe ratio** is 0.767, under 0.95.
- **StepM** doesn't reject a zero alpha at a family-wise error of 10%.
- **The excess after costs and tax** isn't clear enough: the monthly Sharpe ratio over bills has a one-sided p of 0.26 over 22 months, against a level of 10%.

**The sales.** Of the 412 positions, 368 were sold in full before the close and 6 in part. The other 38 were held to the payout, because the market closed before the sale began or no buyer came. The median time from the last purchase to the last sale was 3.6 hours.

**Did the thesis hold?** It isn't refuted by its own test, and it isn't shown either.

- **The variance fell, as expected.** The spread of a position's return halved, and the loss of 2026 is gone: both years earned a little.
- **The drawdown didn't fall, against what was expected.** It is 31.6%, from August 2025 to April 2026. Three hours of a contract that ends within a day still carry much of Bitcoin's risk. No day lost more than 5.5%, so the drawdown is a long run of losses and not one event.
- **Little of the jump comes back.** The rule fades jumps of 10c or more. Over the positions that sold, the sale price was above the purchase price by 0.8c on average, and by 1.2c at the median, before fees. That is about a tenth of the smallest jump.
- **The return on each dollar depends on the sizes.** It is +2.9%, so the refutation at 0 or below didn't happen, and the bankroll beat bills. But the mean position, with each one counted the same, earned −0.1%, and its interval holds 0. Thin markets fill only part of an order, with a median cost of $1,104 a position, so the larger fills weigh more in the dollar result.

So the earlier unit's variance did not hide an edge of a few cents a contract. With that variance halved, what is left is close to 0. A jump of the price in a quiet hour is mostly not an overreaction that a taker can trade.

No `source` is set, so there is no after-the-source check.

## What it did without

- **No order book.** Each purchase and each sale fills at later taker trades. Of 887 orders, 475 didn't fill, some of them repeats in a market that filled later or was already held. A purchase cost 0.5c more on average than the price that the rule read. The bid and ask at the decision would show how much of the jump was only the spread: a last trade at the ask, then one at the bid, looks like a move.
- **Coinbase, not the resolution source.** The markets resolve on Binance's BTC/USDT, and an hourly close misses a move that came and went inside the hour.
- **A short sample.** The daily series starts in March 2025, so the test has 652 days and no crisis window.

The `wanted` entries in the spec list the data that would help.

## Literature

All three sources are already reviewed in `docs/literature/` (`polymarket-mean-reversion.md`, `kalshi-makers-takers.md`, `kalshi-contract-efficiency.md`). This unattended run read no new source, so it opened no literature issue.
