# Follow new wallets' large bets in Polymarket's daily Bitcoin markets

Draw `draw-1217153121`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision.

The draw put `POLYMARKET-US-ELECTIONS` first, as the one prediction-market ticker that no strategy uses. It was not taken. Its only source, `polymarket-prices`, holds one price at each step, with no size and no side, and the contract replay can't fill an order from it (`open_familyoffice/data/markets/polymarket_prices.py`). So no strategy can trade it yet. The report idea for `POLYMARKET-BTC-MONTHLY`, a touch price from Bitcoin's volatility, needs each market's strike, which the fetcher doesn't store yet. This unit takes the next suggested ticker that the data can trade, `POLYMARKET-BTC-DAILY-WALLETS`, whose only units are the three wallet-copy rules.

## In brief

- **Claim:** A large bet from a wallet new to Polymarket's daily Bitcoin markets is informed, so following it earns more than bills after fees.
- **Rule:** At 00:00 UTC each day, buy the side that new wallets holding USD 500 or more bought on net in the market that closes that day, with 5% of the bankroll.
- **Result:** Sharpe -0.81 and -52.7% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 87.8%; rejected.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, a large bet from a wallet that is new to the series is informed. So the side that new wallets with positions of USD 500 or more bought on net, bought as a taker at the start of the market's last day and held to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Mitts and Ofir (2026) screen Polymarket's trades for informed bets. Their screens are a bet's size against other bets, its size against the wallet's own bets, its timing before the event, how one-sided the wallet is, and its profit. They flag 210,718 wallet–market pairs that won 69.9% of the time. Their best-known case is six new wallets that made about USD 1.2 million on one contract. A new wallet with a large bet is the pattern of a trader who came to the market for one piece of knowledge.

Two of those screens can be read before the outcome: size and newness. Profit can't be, and the repo's review of the paper notes that a screen with profit in it picks winners by construction. So this unit tests the two causal screens alone, in a market where a follower can act on them.

Why it might earn money here: a new wallet that bets USD 500 or more on one day's Bitcoin move may be a trader with a better model of Bitcoin's price, such as one who reads Bitcoin's options or the order books of larger exchanges. Such a trader comes to Polymarket only when the price there is wrong. The losers are the takers and makers on the other side, who price the market without that model.

Why it may fail, known before this test:

- The outcome is Bitcoin's price at noon New York time, which trades on far deeper markets. Nobody has inside knowledge of it, unlike Mitts and Ofir's military strikes and product launches. The repo's `polymarket-wallet-copy` paper makes this point for its own copy rules.
- A new wallet may be an old trader's new address, or a gambler's first bet, not a sign of knowledge.
- The three wallet-copy rules, which follow wallets with a skilled record, were rejected. Polymarket's daily Bitcoin prices beat a model from Bitcoin's own price (`polymarket-btc-daily-fair-value`).
- The follower buys at the next day's taker trades, hours after the bets, and pays the fee.

I expect it to fail. It is a test of whether size and newness alone carry the information that the screen finds, where an insider story can't apply.

## The sources

- Mitts, J. and Ofir, M. (2026), "From Iran to Taylor Swift: informed trading in prediction markets", working paper on SSRN (`docs/literature/informed-trading-prediction-markets.md`). The review read the authors' own account, published on the Harvard Law School Forum on Corporate Governance on 25 March 2026. Their data run from "February 2024 to February 2026", with no day, so the spec gives no sample end. It gives `published: 2026-03-25`, the date of the account read, so the after-the-source check splits there.
- Reichenbach and Walther (2026) and the repo's `papers/polymarket-wallet-copy/` paper, for the wallet data and the copy rules' result.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY` or `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report covers them. The rule uses no edge.

## The exact rule

At 00:00 UTC each day, the rule reads each open market's trades up to then, each with its taker's wallet. It keeps the first market in which it saw each wallet trade. A wallet is new in a market when that market is the first in which the rule saw it.

1. Skip the first `burn_in` = 30 days, so that "new" means new to a series already read for a month.
2. For the market that closes within `days_to_close` = 1 day (the one that closes at noon New York time that day), take each new wallet's net dollars: the dollars it paid for Up, less those for Down. Keep the wallets whose net is at least `min_dollars` = USD 500 either way, Mitts and Ofir's floor.
3. Add the kept wallets' nets. When the sum is above 0, the side is Up; below 0, Down.
4. When that side last traded from `low` = 5c to `high` = 95c, buy it with `stake` = 5% of the bankroll, as a taker who pays Polymarket's fee. The replay fills it at later trades in which a taker bought the same side, up to the market's close. Hold it to resolution. Buy each market at most once.

The benchmark is cash. One set of parameters is run, with no search.

## The result expected, and what refutes it

Expected: a return a year near bills or below, and a verdict of rejected.

Refuted if the return on each dollar staked, after fees, is at or below 0, or if the bankroll earns at or below bills over the test.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-new-wallet-follow`, on the series' 643 markets from 14 March 2025 to 16 December 2026, with 1.69 million trades, each with its taker's wallet. The markets come from the Modal Volume's copy (`volume-staging/prediction-markets`). The contract replay fills each order as a taker at the later trades in which a taker bought the same side, up to the market's close, and charges Polymarket's fee at the rate in force then. Idle cash earns the three-month bill rate, and the verdict is after United Kingdom tax. It is one trial, with no search.

## The result

**Rejected.** The thesis is refuted: the bankroll lost 73.1% in all, -52.7% a year, against bills' +4.0% a year. The Sharpe ratio was -0.81 and the drawdown 87.8%. The deflated Sharpe ratio was 0.14, StepM didn't reject zero, and the excess after costs and tax and the drawdown cap both failed.

- **Bets.** 295 orders, all filled, on 295 of the 609 days after the first month: about one day in two had a new wallet with USD 500 or more on one side. Fees were 0.73% of the starting capital.
- **The side's record.** The side bought won 52.9% of its markets, at a mean first fill of 54.8c. So it won less often than its price, and a dollar staked lost 8.3c before fees. The side was Up in 53% of the bets, so the rule had no lean of its own.
- **After the source.** Split at 25 March 2026, the date of the authors' account: before it, 222 bets, a win rate of 51.4% at a mean fill of 55.2c, and a Sharpe ratio of -2.03 over 375 days. After it, 73 bets, a win rate of 57.5% at 53.7c, +8.2c on a dollar staked, and a Sharpe ratio of +1.07 over 267 days, with a mean excess of +0.19% a day. The edge after the date is under one standard error of the win rate (about 5.8 points on 73 bets), and it comes after a year of losses. It is noise until another test shows it, and this unit's verdict doesn't rest on it.

The new wallets' large bets carried no information that the price lacked. This agrees with the `polymarket-wallet-copy` paper: in a market whose outcome is a price that trades on deeper exchanges, there is no inside knowledge for a screen to find. Mitts and Ofir's screen may still find it in event markets, where a few people know the answer. This test can't speak to those.

## What it did without

- **A wallet's true age.** "New" means new to this series as the rule read it, from the start of the wallet data. A wallet may be old on Polymarket, or a known trader's new address. The rule also reads each market only up to the midnight before its close, so a wallet's first trade in a market's last 16 hours is never seen.
- **Mitts and Ofir's other screens.** Timing before the event and the wallet's one-sidedness were not used, and their profit screen can't be read before the outcome.
- **An order book.** The rule reads the last trade, and fills at later taker trades, not at a quoted ask.

Under `wanted`, the spec asks for each wallet's first transaction on Polygon, so that "new" means new to Polymarket.

## Literature

The thesis rests on `docs/literature/informed-trading-prediction-markets.md` and the repo's `polymarket-wallet-copy` paper, both already here. No new source was read, so no literature issue was opened.
