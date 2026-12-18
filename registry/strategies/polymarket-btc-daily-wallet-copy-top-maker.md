# Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets with a maker's bid

Draw `draw-1218174447`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top`. This thesis was written before any test.

## The claim

When the 20 most skilled wallets in Polymarket's daily Bitcoin up-or-down markets buy a side on net in the last hour, a bid for that side that rests on the book at its last price for the next hour earns more than the bill rate. It earns more than the taker copy of `polymarket-btc-daily-wallet-copy-top` did.

## What failed before, and what this changes

The repo's paper `papers/polymarket-wallet-copy/` tests `polymarket-btc-daily-wallet-copy-top`. That rule lost 20.9% a year. Its 502 settled positions lost 2.7% a dollar. The paper finds two causes:

- **The delay.** A follower of the top 20 wallets earns 0.0% a dollar at the leaders' own price, +0.2% at the next trade, and −7.0% an hour later (t = −3.6), after the taker fee. The hourly rule buys in the hour after its decision, so it pays for the move of that hour.
- **The taker's costs.** The top wallets only break even as takers. A follower who also takes pays the spread and Polymarket's taker fee, so it has no edge left.

This revision changes only how the rule buys. In place of a taker order, it rests a maker's bid for the side at the side's last price at the decision. The bid fills only at a later trade below that price. So the follower never pays more than the market price at the decision, which removes the hour's move against it. It pays no spread and, in the repo's cost model, no taker fee. The ranking, the wallets, the window, the band and the stake stay as they were.

## The mechanism

The top wallets' trades carry some information about Bitcoin's price at noon: their decile lost 0.6% a market, against 10% to 16% for most deciles. A follower who buys at the price before the move keeps that information. A maker who rests a bid also earns the spread that the takers pay, from the wallets that the paper shows lose 10% to 16% a market.

Who loses to it: the takers who sell the side to the bid, which are mostly the wallets that lose in every decile below the top.

Why it may fail, known before this test:

- **Adverse selection.** The bid fills only when a taker sells the side below its last price. That happens when Bitcoin moves against the side. So the bid fills most when the leaders' side is losing, and least when it is winning. `polymarket-btc-monthly-no-maker` lost 19.5% a year as a maker in the monthly series.
- **Few fills.** The taker copy filled 503 of 4,628 orders. A maker fills only at trades strictly below its bid, so it may fill fewer.
- **Little to copy.** The top wallets only break even. Their record may come from speed, which a follower an hour late can't copy at any price.

## The sources

- Reichenbach, F. and Walther, M. (2026), on market selection among Polymarket traders (`docs/literature/polymarket-market-selection.md`). They find that skilled wallets persist out of sample, but that a copier's gain was gone within seconds of delay by late 2025. They class a wallet with at least 25 resolved markets. The review gives their data's end as 28 April 2026, and the SSRN date as 4 December 2026, as the family's specs do. The spec gives `sample_end: 2026-04-28` and `published: 2026-12-04`.
- The repo's paper `papers/polymarket-wallet-copy/`, for the ranking, the follower's gain at each delay and the failure of the taker copy.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY` or `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report covers them. The rule uses no edge.

## The exact rule

Each hour, the rule reads each open market's trades up to then, each with its taker's wallet, and the payouts of the markets that settled by then.

1. For each wallet, take its return per dollar as a taker in each settled market, and the t-statistic of their mean. A wallet is eligible with at least `min_markets` = 25 settled markets.
2. Take the `top` = 20 eligible wallets with the highest t-statistic above 0. Ties go to the lower id.
3. For each open market, add the net dollars that those wallets paid in the last `window` = 1 hour: + for Up, − for Down. When the sum is above 0, they bought Up; below 0, Down.
4. When that side last traded from `low` = 5c to `high` = 95c, rest a bid for it at that last price, with `stake` = 5% of the bankroll, as a maker. The replay fills it, at the bid, at the trades of the next hour that went below the bid. Hold it to resolution. Buy each market at most once.

Every parameter is that of `polymarket-btc-daily-wallet-copy-top`. The only change is the maker's bid at the last price. The spec names the family `polymarket-btc-daily-wallet-copy-top`, so its deflated Sharpe ratio counts the family's trials. One set of parameters is run, with no search. The benchmark is cash.

## The result expected, and what refutes it

Expected: fewer fills than the taker copy, and a return a year below bills, because of adverse selection. A verdict of rejected.

Refuted if the mean return on each dollar staked is at or below 0, or if the bankroll earns at or below bills over the test.
