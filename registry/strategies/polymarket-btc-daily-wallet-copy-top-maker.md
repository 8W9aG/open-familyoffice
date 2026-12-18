# Follow the 20 most skilled wallets in Polymarket's daily Bitcoin markets with a maker's bid

Draw `draw-1218174447`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top`. This thesis was written before any test.

## In brief

- **Claim:** A bid that rests at the last price of the side that the 20 most skilled wallets bought earns more than bills, where the taker copy lost.
- **Rule:** Each hour, bid for the side that the top 20 wallets bought on net in the last hour, at its last price, with 5% of the bankroll, and hold it to resolution.
- **Result:** Sharpe -1.70 and -52.9% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 78.7%; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-wallet-copy-top-maker --family`, on the series' 643 markets from 16 March 2025 to 18 December 2026, each trade with its taker's wallet, from the local copy of the Modal Volume's series (`volume-staging/prediction-markets`). The contract replay rests each bid as a maker for the hour after the decision. It fills the bid at its price, at the trades of that hour below it, up to each trade's size. Idle cash earns the three-month bill rate, and the verdict is after United Kingdom tax. It is one trial, with no search. The run also reran the family's other three members, so that each record counts four trials. No member's verdict changed. A replay of the rule from a scratch script matched the record within 5 × 10⁻⁸ in each period, and gave the position counts below.

## The result

**Rejected.** The thesis is refuted: the bankroll lost 73.4% in all, -52.9% a year, against bills' +4.0% a year. The Sharpe ratio was -1.70 and the drawdown 78.7%. The deflated Sharpe ratio was 0.000 over the family's four trials. StepM didn't reject zero, and the excess after costs and tax and the drawdown cap both failed. The maker's copy did worse than the taker's copy, which lost 20.3% a year in the same rerun.

- **Fills.** The rule sent 4,628 orders, the same as the taker copy, because the ranking and the side are the same. 494 filled, against the taker copy's 503. It paid no fees.
- **The positions.** Of 493 settled positions, 267 won, or 54.2%. The mean return on a dollar staked was -1.0% (t = -0.2), against the taker copy's -2.7%. The median position gained 16.3%. Five cheap contracts that won, each at 2 to 4.3 times their cost, add 2.8 points to the mean. Without them the mean is -3.8%. So the bid filled at a better price than the taker paid, but the bankroll lost more. The bankroll compounds its losses, so the mean per dollar is a poor guide to it here.
- **After the source.** Split at 28 April 2026, the end of Reichenbach and Walther's data: before it, a Sharpe ratio of -1.27 over 409 days, with a mean excess of -0.16% a day. After it, -2.22 over 234 days, with -0.26% a day. The rule lost in both spans, and more after.

The expected cause holds: adverse selection. The bid fills only when a taker sells the side below its last price, which is when Bitcoin has moved against the side. A maker's bid keeps the price at the decision, but it fills on the trades that carry the bad news. This agrees with the `polymarket-wallet-copy` paper: the top wallets only break even, so there is little edge to copy at any price an hour later. It also agrees with `polymarket-btc-monthly-no-maker`, which lost as a maker in the monthly series.

## What it did without

- **An order book.** The replay fills a bid only at later trades below it, not by its place in the queue. It can't see when a bid at the last price would have been first in the queue, or when it would have been last.
- **A faster copier.** The rule decides on the hour. The paper finds that a follower earns about zero at the next trade and a minute later, so a faster maker might keep more of the leaders' price.
- **The makers' records.** The data give only the taker's wallet, so the ranking can't see wallets that mostly make.

Under `wanted`, the spec asks for Polymarket's on-chain fills with both counterparties.

## Literature

The thesis rests on `docs/literature/polymarket-market-selection.md` and the repo's `polymarket-wallet-copy` paper, both already here. No new source was read, so no literature issue was opened.
