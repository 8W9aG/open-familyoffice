# Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets only at a discount that Bitcoin doesn't explain

Draw `draw-1223204023`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top-discount`. This thesis was written before any test.

## In brief

- **Claim:** A side that skilled wallets bought, and that then fell 2c with no help from Bitcoin, is too cheap.
- **Rule:** Each hour, buy the top 20 wallets' side at 2c or more below their price, unless Bitcoin moved against it that hour, and hold it.
- **Result:** Sharpe +0.40 and +12.4% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 24.3%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-wallet-copy-top-unexplained-discount --family --as-of 2026-12-18T18:04:28+00:00`, on the series' markets from 16 March 2025 to 18 December 2026. The trades come from the local copy of the Modal Volume's series, which wasn't pulled again. The run's time is that of the family's last run, so every member reads the same days. The replay fills each order as a taker at the trades of the next hour. Idle cash earns the three-month bill rate, and the verdict is after United Kingdom tax. It is one trial, with no search.

The run also reran the family's other five members, so that each record counts six trials. No member's verdict changed. A replay from a scratch script gave the same total return as the record, and the position counts below.

## The result

**Rejected, and the thesis is refuted.** The bankroll earned 22.7% in all, 12.4% a year, against bills' 4.0% a year. The Sharpe ratio was +0.40 and the drawdown 24.3%. But the thesis set three conditions, and the second failed: the mean return on a dollar staked was +0.35% (t = 0.05), below the parent's +2.1%. Both are means over the settled positions, with the same weight for each. The harness rejects the unit too. The deflated Sharpe ratio was 0.156 over the family's six trials, against the level of 0.95. StepM didn't reject zero. The excess after costs and tax had a one-sided p of 0.31.

- **Fills.** The rule sent 366 orders, against the parent's 1,273. 236 of them filled, against 404. The fees were 0.65% of the starting capital.
- **The positions.** Of 236 settled positions, 133 won, or 56.4%. Without the five best, the mean return per position is -7.4% (t = -1.25).
- **Why the bankroll rose.** That mean gives each position the same weight. The bankroll gives a position more weight when more of its order filled, and when the bankroll was larger. A gain that depends on those weights, while the plain mean is zero, isn't evidence of an edge.
- **After the source.** Split at 28 April 2026, the end of Reichenbach and Walther's data: before it, a Sharpe ratio of +0.88 over 409 days, with a mean excess of +0.070% a day. After it, -0.50 over 234 days, with -0.035% a day. The whole gain came before the split.
- **The exposure.** The thesis expected the rule to fail a check on mean gross exposure. That was wrong: the harness judges a contract strategy on its number of fills, and the check passed.

## Did Bitcoin's move separate news from pressure?

No. This check was made after the result, so it is a description and not a test. It takes the parent's signals and splits them by Bitcoin's move in the same hour. It reads the first signal of each kind in each market, and compares the side's payout with its last price at the decision, before any spread or fee. 191 markets are in both rows.

| Bitcoin's move in the hour | Markets | Payout less last price | Price move in the next hour |
| --- | --- | --- | --- |
| Against the side: the falls that this rule refuses | 359 | +2.6c (t = 1.05) | +0.4c (t = 0.75) |
| Not against the side: this rule | 237 | +1.7c (t = 0.54) | +1.2c (t = 1.36) |

The mechanism says that the first row should be near zero and the second above it. At the payout, the order is the other way round. In the next hour, the order agrees with the mechanism, but neither number can be told from zero. So the hourly sign of Bitcoin's move doesn't pick out the falls that come back.

Most falls came with Bitcoin against the side: 359 markets had such a signal, and 237 had one of the other kind. That fits the parent's first worry, that a fall is mostly news. But the refused falls didn't lose either, so the market priced both kinds about fairly.

## What it did without

- **Bitcoin's price at each purchase.** The rule reads Bitcoin's move over the whole hour, and not from each leader's purchase to the decision. A move before the purchase blurs the split.
- **The passing of time.** The fair price of a side that is behind falls each hour with no move in Bitcoin. The rule counts that fall as pressure.
- **An order book.** The replay fills a taker at the trades that printed in the next hour. It doesn't see the offers at the decision.
- **A fresh sample.** The change was chosen after the results of the earlier members on the same days, which the family has now used six times.

Under `wanted`, the spec asks for Coinbase's minute bars of Bitcoin, and for Polymarket's on-chain fills with both counterparties.

## Literature

The thesis rests on `docs/literature/polymarket-market-selection.md` and the repo's `polymarket-wallet-copy` paper, both already here. No new source was read, so no literature issue was opened.
