# Fade the 20 least skilled wallets in Polymarket's daily Bitcoin markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1218024825`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision.

The draw put `POLYMARKET-US-ELECTIONS` first, as the one prediction-market ticker that no strategy uses. It was not taken. Its only source, `polymarket-prices`, holds one price at each step, with no size and no side, so the contract replay can't fill an order from it. The report ideas for `KALSHI-FED` each have a unit already (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`), or need quotes that the `kalshi` fetcher doesn't store. The report idea for `POLYMARKET-BTC-MONTHLY`, a touch price from Bitcoin's volatility, needs each market's strike, which the `polymarket` fetcher doesn't store. So this unit takes the next suggested ticker that the data can trade, `POLYMARKET-BTC-DAILY-WALLETS`.

## In brief

- **Claim:** The 20 wallets with the worst record in Polymarket's daily Bitcoin markets keep losing, so betting against them earns more than bills after fees.
- **Rule:** Each hour, buy the side opposite to the one that the 20 least skilled wallets bought on net in the last hour, with 5% of the bankroll, and hold it to resolution.
- **Result:** Sharpe -1.25 and -54.7% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 77.8%; rejected.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, the wallets with the worst record keep losing. So the side opposite to the one that the 20 least skilled wallets bought on net in the last hour, bought as a taker in the next hour and held to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

The repo's paper `papers/polymarket-wallet-copy/` ranks each wallet by the t-statistic of its return per dollar in the markets that settled before each cut-off. Skill persists in rank: in the next 30 days, the bottom decile lost 15.4% a market and the top decile lost 0.6%, a spread of 14.8 points (t = 2.1). Copying the top wallets failed because the best wallets only break even and a follower can't take their edge. The other end of the ranking is a different test. A loser doesn't need to be fast to lose. If the worst wallets lose because they buy the wrong side, not only because they pay the spread, then the other side is cheap after they buy, and a slow follower can buy it.

Who loses to it: wallets that keep paying for the side that loses, such as gamblers who bet on a feeling about Bitcoin's next day.

Why it may fail, known before this test:

- The same paper finds that every decile lost, from 10% to 16% a market for deciles 2 to 8. Most of a loser's loss is the spread that a taker pays, and the fader pays that spread too, with Polymarket's fee. Only the loss beyond the typical wallet's is the fader's edge, and decile 1 lost about as much as decile 2.
- Reichenbach and Walther's contrarian test, which bought the other side of the 500 least skilled traders across all of Polymarket, found no consistent gain (`docs/literature/polymarket-market-selection.md`).
- The fader buys at the next hour's taker trades on its side, so the price may have moved back before it fills.
- Bitcoin's price at noon New York time trades on much deeper markets. Polymarket's daily prices beat a model from Bitcoin's own price (`polymarket-btc-daily-fair-value`), so the price that the fader pays may already be fair.

I expect it to fail. It tests whether the bottom of a ranking that persists carries an edge that the top did not.

## The sources

- Reichenbach, F. and Walther, M. (2026), on market selection among Polymarket traders (`docs/literature/polymarket-market-selection.md`). They class a trader as unskilled at a t-statistic below −3.0 over at least 25 resolved markets, and test a contrarian rule against the 500 least skilled. The review gives their data's end as 28 April 2026, and the SSRN date as 4 December 2026, as the wallet-copy specs do. The spec gives `sample_end: 2026-04-28` and `published: 2026-12-04`.
- The repo's paper `papers/polymarket-wallet-copy/`, for the ranking, the persistence of the bottom decile and the copy rules' results.

This unattended run searched no web. It rests on the pages above only.

## Its relation to the wallet-copy family

The rule ranks wallets with the same `wallet_book` as `polymarket-btc-daily-wallet-copy-top`, `-random` and `-consensus`. Those three were pre-registered as one family of rules that follow wallets. This rule bets against wallets, so it is a new unit, not a revision of a follower, as `polymarket-btc-daily-new-wallet-follow` was. It doesn't name that family, so its deflated Sharpe ratio counts its own trial only. The write-up gives its deflated Sharpe ratio over the four trials as well.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY` or `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report covers them. The rule uses no edge.

## The exact rule

Each hour, the rule reads each open market's trades up to then, each with its taker's wallet, and the payouts of the markets that settled by then.

1. For each wallet, take its return per dollar as a taker in each settled market, and the t-statistic of their mean. A wallet is eligible with at least `min_markets` = 25 settled markets.
2. Take the `bottom` = 20 eligible wallets with the lowest t-statistic below 0. Ties go to the lower id.
3. For each open market, add the net dollars that those wallets paid in the last `window` = 1 hour: + for Up, − for Down. When the sum is above 0, they bought Up; below 0, Down.
4. Take the other side. When it last traded from `low` = 5c to `high` = 95c, buy it with `stake` = 5% of the bankroll, as a taker who pays Polymarket's fee. The replay fills it at the next hour's trades in which a taker bought that side. Hold it to resolution. Buy each market at most once.

Every parameter mirrors `polymarket-btc-daily-wallet-copy-top`, with the ranking turned over. The benchmark is cash. One set of parameters is run, with no search.

## The result expected, and what refutes it

Expected: a return a year below bills, and a verdict of rejected.

Refuted if the return on each dollar staked, after fees, is at or below 0, or if the bankroll earns at or below bills over the test.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-wallet-fade-bottom`, on the series' 643 markets from 16 March 2025 to 18 December 2026, each trade with its taker's wallet, from the Modal Volume's copy (`volume-staging/prediction-markets`). The contract replay fills each order as a taker at the trades of the next hour in which a taker bought the same side, and charges Polymarket's fee at the rate in force then. Idle cash earns the three-month bill rate, and the verdict is after United Kingdom tax. It is one trial, with no search. A replay of the rule from a scratch script matched the record within 5 × 10⁻⁸ in each period, and gave the position counts below.

## The result

**Rejected.** The thesis is refuted: the bankroll lost 75.2% in all, -54.7% a year, against bills' +4.0% a year. The Sharpe ratio was -1.25 and the drawdown 77.8%. The deflated Sharpe ratio was 0.049 over one trial. Over the four trials that share the wallet ranking, it can only be lower, so it was not computed again. StepM didn't reject zero, and the excess after costs and tax and the drawdown cap both failed.

- **Bets.** The rule sent 3,487 orders, and 543 filled. The other 2,944 found no taker trade on the faded side in the next hour. A market can get an order in each hour that the worst wallets trade it, until one fills, so the orders count hours, not markets. Fees were 1.31% of the starting capital.
- **The side's record.** Of 542 settled positions, the faded side won 261, or 48.2%. The mean return on a dollar staked was -13.6%, after fees. So the side opposite to the worst wallets lost about as much as the paper's typical wallet: deciles 2 to 8 lost 10% to 16% a market, before fees. Betting against the losers made the fader one of them.
- **After the source.** Split at 28 April 2026, the end of Reichenbach and Walther's data: before it, a Sharpe ratio of -0.83 over 409 days, with a mean excess of -0.14% a day. After it, -1.86 over 234 days, with -0.27% a day. The rule lost in both spans.

This agrees with the `polymarket-wallet-copy` paper and with Reichenbach and Walther's contrarian test. The worst wallets lose mostly because they pay the spread as takers, not because they choose the wrong side. A fader who also takes pays the same spread and the fee, and gets no edge from their choice. A rank that persists at both ends does not give a follower or a fader money in this series.

## What it did without

- **An order book.** The rule reads the last trade, and fills only at later taker trades on its side, not at a quoted ask. 84% of its orders found no such trade within the hour.
- **The makers' records.** The data give only the taker's wallet. A wallet's record counts only its taker trades, so a wallet that loses as a maker is not ranked by those losses.
- **A finer delay.** The rule decides on the hour, and fills in the next hour, so it fades a trade up to two hours late.

Under `wanted`, the spec asks for an order-book archive and for Polymarket's on-chain fills with both counterparties.

## Literature

The thesis rests on `docs/literature/polymarket-market-selection.md` and the repo's `polymarket-wallet-copy` paper, both already here. No new source was read, so no literature issue was opened.
