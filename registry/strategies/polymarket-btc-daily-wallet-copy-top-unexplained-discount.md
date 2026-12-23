# Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets only at a discount that Bitcoin doesn't explain

Draw `draw-1223204023`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top-discount`. This thesis was written before any test.

## The claim

The 20 most skilled wallets in Polymarket's daily Bitcoin up-or-down markets sometimes buy a side on net in the last hour, and that side then trades 2c or more below the price that they paid. When Bitcoin's own price didn't move against the side in that hour, the lower price is pressure and not news. A taker who buys the side then, and holds it to resolution, earns more than bills.

## What failed before, and what this changes

`polymarket-btc-daily-wallet-copy-top-discount` bought every such fall of 2c or more. It lost 19.4% a year. Its mean return on a dollar staked was +2.1% (t = 0.4), which can't be told from zero. Its write-up names what the rule lacked: "The rule can't tell a fall that follows Bitcoin from one that comes from other takers' pressure. The mechanism needs that difference."

This revision adds that difference. It reads Coinbase's hourly closes of Bitcoin, as known at the decision. It buys only when Bitcoin's move over the same hour is not against the side: at or above zero for Up, and at or below zero for Down. The wallets, their ranking, the window, the discount, the band and the stake stay as they were.

## The mechanism

Each market pays on Bitcoin's price at noon New York time against its price at noon the day before. So the fair price of Up rises and falls with Bitcoin. A side can fall 2c below the leaders' price for two reasons:

- **News.** Bitcoin moved against the side. The lower price is fair, and a buyer earns nothing before costs.
- **Pressure.** Other takers sold the side while Bitcoin stood still or moved in its favour. The lower price is then too low, and the payout doesn't know about the pressure.

The parent bought both. This rule buys only the second. Who loses to it: the takers who sold the side with no fall in its fair value. In the paper `papers/polymarket-wallet-copy/`, most deciles of wallets lose 10% to 16% a market.

Why it may fail, known before this test:

- **The clock is coarse.** The leaders may buy late in the hour. Bitcoin can rise early in the hour and fall after their purchase, and the hourly closes show only the sum. Some falls that pass the filter are then still news.
- **Time is news too.** When a side is behind, its fair price falls as the hours pass, with no move in Bitcoin.
- **Few trades.** The filter removes most falls if most are news. The mean gross exposure of the parent was 0.95%, under the harness's least of 1%, so this rule should fail that check also.
- **Costs.** The follower still pays the spread and the fee, from an edge of a few cents at most.
- **Hindsight.** The change was chosen after the results of the family on the same days. So this isn't a fresh sample, and the run counts as one more trial of the family.

## The sources

- Reichenbach, F. and Walther, M. (2026), on market selection among Polymarket traders (`docs/literature/polymarket-market-selection.md`). The family's specs give their data's end as 28 April 2026 and the paper's date as 4 December 2026. This spec does the same.
- The repo's paper `papers/polymarket-wallet-copy/`, for the ranking and the follower's gain at each delay.
- The write-up of `polymarket-btc-daily-wallet-copy-top-discount`, for what failed.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY` or `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report covers them. The rule uses no edge. Its link from Bitcoin to these markets is their payout rule, not a statistical one.

## The exact rule

Steps 1 to 5 are the parent's. Step 6 is new.

1. For each wallet, take its return per dollar as a taker in each settled market, and the t-statistic of their mean. A wallet is eligible with at least `min_markets` = 25 settled markets.
2. Take the `top` = 20 eligible wallets with the highest t-statistic above 0. Ties go to the lower id.
3. For each open market, add the net dollars that those wallets paid in the last `window` = 1 hour: + for Up, − for Down. Above 0, the side is Up. Below 0, the side is Down.
4. Take the leaders' price: the dollars that those wallets paid for that side in the window, over the contracts of it that they bought.
5. Keep the side when its last price is at least `discount` = 2c below the leaders' price, and is from `low` = 5c to `high` = 95c.
6. Take Coinbase's hourly closes of `BTC-USD`: the close of the hour that ends at the decision, and the close `window` hours before it. Buy Up only when the later close is at or above the earlier one. Buy Down only when it is at or below. When either close is missing, buy nothing.

Spend `stake` = 5% of the bankroll, as a taker, at the trades of the next hour. Hold to resolution. Buy each market at most once.

Step 6 adds no parameter to set: zero is the only threshold, and the window is the rule's own. One set of parameters is run. The spec names the family `polymarket-btc-daily-wallet-copy-top`. The benchmark is cash.

## The result expected, and what refutes it

Expected: well under the parent's 404 positions, a mean return per dollar above the parent's +2.1%, and a verdict of rejected, because few positions give a wide error.

Refuted if the mean return on each dollar staked is at or below 0, if it is at or below the parent's, or if the bankroll earns at or below bills over the test.
