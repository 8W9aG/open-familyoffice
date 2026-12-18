# Fade the 20 least skilled wallets in Polymarket's daily Bitcoin markets

Draw `draw-1218024825`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision.

The draw put `POLYMARKET-US-ELECTIONS` first, as the one prediction-market ticker that no strategy uses. It was not taken. Its only source, `polymarket-prices`, holds one price at each step, with no size and no side, so the contract replay can't fill an order from it. The report ideas for `KALSHI-FED` each have a unit already (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`), or need quotes that the `kalshi` fetcher doesn't store. The report idea for `POLYMARKET-BTC-MONTHLY`, a touch price from Bitcoin's volatility, needs each market's strike, which the `polymarket` fetcher doesn't store. So this unit takes the next suggested ticker that the data can trade, `POLYMARKET-BTC-DAILY-WALLETS`.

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
