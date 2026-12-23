# Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets only at a price below theirs

Draw `draw-1223142337`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top-maker`. This thesis was written before any test.

## In brief

- **Claim:** The side that the 20 most skilled wallets bought earns more than bills when it can be bought 2c or more below the price that they paid.
- **Rule:** Each hour, buy the side that the top 20 wallets bought on net in the last hour, when it last traded 2c or more below their price, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -0.46 and -19.4% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 43.7%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-wallet-copy-top-discount --family --as-of 2026-12-18T18:04:28+00:00`, on the series' markets from 16 March 2025 to 18 December 2026. The trades come from the local copy of the Modal Volume's series, which wasn't pulled again. The run's time is that of the last run of `polymarket-btc-daily-wallet-copy-top-maker`, so every member reads the same days. The replay fills each order as a taker at the trades of the next hour. Idle cash earns the three-month bill rate, and the verdict is after United Kingdom tax. It is one trial, with no search.

The run also reran the family's other four members, so that each record counts five trials. No member's verdict changed. A replay of the rule from a scratch script matched the record within 5 × 10⁻⁸ in each period, and gave the position counts below.

## The result

**Rejected.** The thesis is refuted by its second condition: the bankroll earned less than bills. It lost 31.5% in all, -19.4% a year, against bills' +4.0% a year. The Sharpe ratio was -0.46 and the drawdown 43.7%, under the cap of 50%. The deflated Sharpe ratio was 0.018 over the family's five trials. StepM didn't reject zero, and the excess after costs and tax failed.

- **Against the earlier copies.** The rule did better than the maker copy, which lost 52.9% a year. It did about the same as the taker copy, which lost 20.3% a year. So the discount avoided the maker's loss, but it found no gain.
- **Fills.** The rule sent 1,273 orders, against 4,628 for each earlier copy. 404 of them filled, against 503 for the taker copy. So the expectation of far fewer positions was wrong: in 405 of the 503 markets with a signal, the side fell 2c below the leaders' price in some hour. The fees were 1.00% of the starting capital.
- **The positions.** Of 403 settled positions, 214 won, or 53.1%. The mean return on a dollar staked was +2.1% (t = 0.4), which can't be told from zero. Five cheap contracts that won, each with a gain of 3.2 to 4.0 times its cost, carry that mean. Without them it is -2.3% (t = -0.5). The bankroll compounds its losses and the mean per dollar doesn't, so the bankroll can lose while the mean is above zero.
- **After the source.** Split at 28 April 2026, the end of Reichenbach and Walther's data: before it, a Sharpe ratio of -0.30 over 409 days, with a mean excess of -0.045% a day. After it, -0.51 over 234 days, with -0.055% a day. The rule lost in both spans.

## Did the discount help?

This check was made after the result, so it is a description and not a test. It takes the first signal of each kind in each market. It compares the side's payout with its last price at the decision, before any spread or fee. One market can be in more than one row.

| The side's last price against the leaders' price | Markets | Payout less last price | Price move in the next hour |
| --- | --- | --- | --- |
| 2c or more below: this rule | 405 | +1.7c (t = 0.7) | +0.6c (t = 1.1) |
| Within 2c | 450 | -1.5c (t = -0.7) | +0.1c (t = 0.3) |
| 2c or more above | 432 | -5.3c (t = -2.3) | -1.5c (t = -2.9) |
| Every signal | 503 | -1.0c (t = -0.5) | -0.7c (t = -1.8) |

The order of the rows agrees with the mechanism: a side that rose after the leaders bought it did worst, and one that fell did best. But the gain after a fall is within noise, and it is too small to survive the replay's costs and compounding. The clearest number is the loss after a rise. It suggests that a price that ran up after the leaders' purchase had gone too far. That is a split found after the test, on days that the family has now used five times. A rule built on it would be a new trial of this family, and would need markets after 18 December 2026 to be believed.

## What it did without

- **An order book.** The replay fills a taker at the trades that printed in the next hour. It doesn't see the offers at the decision, so it can't say what the last price would really have cost.
- **Bitcoin's own price.** The rule can't tell a fall that follows Bitcoin from one that comes from other takers' pressure. The mechanism needs that difference.
- **A fresh sample.** The change was chosen after the results of the earlier members on the same days.

Under `wanted`, the spec asks for Polymarket's on-chain fills with both counterparties.

## Literature

The thesis rests on `docs/literature/polymarket-market-selection.md` and the repo's `polymarket-wallet-copy` paper, both already here. No new source was read, so no literature issue was opened.
