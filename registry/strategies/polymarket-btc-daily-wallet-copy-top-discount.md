# Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets only at a price below theirs

Draw `draw-1223142337`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top-maker`. This thesis was written before any test.

## The claim

The 20 most skilled wallets in Polymarket's daily Bitcoin up-or-down markets sometimes buy a side on net in the last hour, and that side then trades 2c or more below the price that they paid. A taker who buys the side then, and holds it to resolution, earns more than bills. The taker also earns more than the two earlier copies of those wallets did.

## What failed before, and what this changes

Two members of the family follow the same wallets into the same side, and each failed for its own reason:

- **The taker copy paid for the move.** `polymarket-btc-daily-wallet-copy-top` lost 2.7% a dollar. The paper `papers/polymarket-wallet-copy/` finds that a follower earns 0.0% a dollar at the leaders' own price, and −7.0% an hour later (t = −3.6). So the hourly follower buys after the price has moved.
- **The maker copy was filled by bad news.** `polymarket-btc-daily-wallet-copy-top-maker` rested a bid at the last price. It lost 52.9% a year. Its write-up gives adverse selection as the cause. The bid filled only when the side fell after the decision, and the rule couldn't refuse that fill.

This revision changes when the rule buys. It compares the side's last price with the mean price that the leaders paid in the hour. It buys only when the last price is at least 2c lower. That addresses both failures:

- The rule doesn't chase. It never decides to buy a side that has risen since the leaders bought it.
- The fall comes before the decision, not after it. The order is a taker's, so it fills at the next hour's trades whether the side rises or falls. Later bad news doesn't choose the fills.

The ranking, the wallets, the window, the band and the stake stay as they were.

## The mechanism

The price of a side can fall below the leaders' price for two reasons. The first is news: Bitcoin moved against the side, and the lower price is fair. The second is pressure from other takers, most of whom lose. Then the price is too low, and it should come back by resolution. The leaders' purchase is a reason to give the second cause more weight.

Who loses to it: the takers who sold the side after the leaders bought it. In the paper, most deciles of wallets lose 10% to 16% a market.

Why it may fail, known before this test:

- **The fall is mostly news.** The market settles on Bitcoin's price, which trades on deeper exchanges. A fall of 2c in an hour is then mostly a fair change, and the leaders' purchase is stale.
- **Little to copy.** The leaders only break even at their own price. At a fair lower price, the follower also breaks even before costs, and loses the spread and the fee.
- **Hindsight.** The change was chosen after the results of the earlier members on the same days. So this isn't a fresh sample, and the run counts as one more trial of the family.

## The sources

- Reichenbach, F. and Walther, M. (2026), on market selection among Polymarket traders (`docs/literature/polymarket-market-selection.md`). They find that skilled wallets persist out of sample, but that a copier's gain was gone within seconds of delay by late 2025. The family's specs give their data's end as 28 April 2026 and the paper's date as 4 December 2026. This spec does the same.
- The repo's paper `papers/polymarket-wallet-copy/`, for the ranking and the follower's gain at each delay.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY` or `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report covers them. The rule uses no edge.

## The exact rule

Each hour, the rule reads each open market's trades up to then, each with its taker's wallet, and the payouts of the markets that settled by then.

1. For each wallet, take its return per dollar as a taker in each settled market, and the t-statistic of their mean. A wallet is eligible with at least `min_markets` = 25 settled markets.
2. Take the `top` = 20 eligible wallets with the highest t-statistic above 0. Ties go to the lower id.
3. For each open market, add the net dollars that those wallets paid in the last `window` = 1 hour: + for Up, − for Down. When the sum is above 0, the side is Up. When it is below 0, the side is Down.
4. Take the leaders' price: the dollars that those wallets paid for that side in the window, over the contracts of it that they bought.
5. Buy the side when its last price is at least `discount` = 2c below the leaders' price, and is from `low` = 5c to `high` = 95c. Spend `stake` = 5% of the bankroll, as a taker, at the trades of the next hour. Hold it to resolution. Buy each market at most once.

The 2c is set from costs, not from a search: it is about a spread of 1c, plus Polymarket's taker fee of at most 0.25c a contract on recent markets, with a small margin. Every other parameter is that of the two earlier copies. One set of parameters is run. The spec names the family `polymarket-btc-daily-wallet-copy-top`. The benchmark is cash.

## The result expected, and what refutes it

Expected: far fewer positions than the 503 of the taker copy, a mean return per dollar near zero, and a verdict of rejected.

Refuted if the mean return on each dollar staked is at or below 0, or if the bankroll earns at or below bills over the test.
