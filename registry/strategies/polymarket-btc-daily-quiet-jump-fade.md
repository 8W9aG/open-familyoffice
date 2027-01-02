# Fade a jump in Polymarket's daily Bitcoin market when Bitcoin itself didn't move

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1217001645`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, which has prices with no size or side, so the contract replay can't fill it. The Polymarket Bitcoin monthly markets name no strike in their stored data, so a touch-price rule can't be tested yet. This unit uses `POLYMARKET-BTC-DAILY`, the draw's third suggestion, with Coinbase's hourly Bitcoin bars as the signal. Before this thesis, only the summaries of these units were read: `polymarket-btc-daily-quiet-flow-fade` (Sharpe +1.00, rejected), `polymarket-btc-daily-fair-value` and its revision (both rejected), `polymarket-btc-daily-final-hours-favourites` (rejected), `kalshi-hourly-jump-fade` (rejected) and `kalshi-jump-fade-maker` (rejected). No price or payout of a daily market was read for this unit.

## In brief

- **Claim:** A 10c jump in Polymarket's daily Bitcoin market over 3 hours in which Bitcoin barely moved goes too far.
- **Rule:** Each hour, when Bitcoin barely moved in 3 hours, buy the side whose price fell 10c or more, at 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.53 and +17.3% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 30.6%; rejected.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, a move of the Up price of 10c or more over 3 hours in which Bitcoin's own price barely moved is an overreaction. The side that fell, bought as a taker and held to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Each market is a binary option on Bitcoin's price at noon New York time against its price at noon the day before. Its fair value moves with Bitcoin's price and with the time left. So a large move of the Up price has two kinds of cause:

- **News:** Bitcoin moved, and the price follows it. Fading that move loses.
- **Flow with no news:** a large order, or a run of takers, walks a thin book, and Bitcoin didn't move. Then the price is away from the value that Bitcoin's price gives, and it should come back.

When Bitcoin didn't move, the jump can't be of the first kind, except for the effect of time, which is small over 3 hours away from the close. So the side that fell is cheap. The losers are the takers who pushed the price with no news, and the makers who rested at the old price are paid.

This rule differs from `polymarket-btc-daily-quiet-flow-fade`, which fades the takers' share of contracts, not the price. A one-sided flow may not move the price, and a price may move on a few large trades. It differs from `kalshi-hourly-jump-fade`, which faded any jump in Kalshi's macro markets, with no measure of news, and was rejected. It was chosen knowing those results, so its idea is not free of them.

It may fail for these reasons, known before this test:

- The fill is a later taker trade on the side bought. After a jump, those trades may come only after the price came back, so the fill may give up the gain.
- Polymarket's markets resolve on Binance's price, and Coinbase's hourly close may miss a move that came inside the hour, or on another venue.
- `polymarket-btc-daily-fair-value` and its revision found the market's price a better chance than a model from Bitcoin's price. The market may know something that the rule doesn't.
- Bixhili (2026) finds naive contrarian rules on Kalshi lose.

## The sources

- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market" (`docs/literature/kalshi-makers-takers.md`). Takers lose much more than makers. It gives no single day of publication, so the spec has no `source`, and no after-the-source split is made.
- Dujava (2026), Quantpedia, "Exploiting mean-reversion in decentralized prediction markets" (`docs/literature/polymarket-mean-reversion.md`). A buy-the-dip rule on three Polymarket contracts beats buy-and-hold at no cost but mostly fails at 0.1% a trade. This unit tests reversion over many markets, with a measure of news.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: naive contrarian rules on Kalshi lose.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`, as of 2026-12-15) has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The rule

Each hour `at`, from 3 hours after a market's first noon to 1 hour before its second noon:

1. Read Coinbase's hourly closes of Bitcoin (`coinbase-exchange`, `BTC-USD`) as known at `at`. Bitcoin is quiet when the size of its log move over the last 3 hours is at most 0.5 × σ × √3, where σ² is the mean squared hourly log return of the last 168 hours (`days: 7`). With any hour missing, or no move at all, the rule does nothing.
2. For each market, read its last trade, which must be in the last hour (`fresh: 1`). Read its price before from its last trade strictly before 1 hour before `at`, which must be in the last 3 hours (`base: 3`). So both trades fall in the hours over which Bitcoin was quiet.
3. When the Up price, in whole cents, rose by 10c or more (`move: 0.10`), buy Down. When it fell by 10c or more, buy Up.
4. Buy only a side priced from 15c to 85c (`low`, `high`), with 5% of the bankroll (`stake: 0.05`), as a taker who pays Polymarket's fee. The replay fills it at the next trade on that side within the hour and holds it to resolution. It buys a market at most once.

The benchmark is cash. The parameters are fixed before the test: the quiet filter is the one of `polymarket-btc-daily-quiet-flow-fade`, and the move and the band are those of `kalshi-hourly-jump-fade`. No other value is tried.

## Expected result, and what refutes it

Expected: a positive return on each dollar staked after fees, and a bankroll that earns more than bills over 2025 to 2026, with few trades, maybe tens to a hundred.

Refuted if the return on each dollar staked after fees is at or below 0, or the bankroll earns at or below bills. With fewer than about 30 filled positions, the test can't tell, and the verdict says so.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-quiet-jump-fade`, once, with the parameters above. It is the unit's only trial. The contract replay decides each hour, fills each order as a taker at later trades on its side within the hour, charges Polymarket's fee, and holds each position to its payout. Idle cash earns the three-month bill rate. The positions' figures below come from a rerun of the same replay in a scratch script, which read `Replay.position_returns` and `Replay.payoffs`.

## The result

**Rejected**, from 2025-03-16 to 2026-12-06 (631 days), in `backtests/polymarket-btc-daily-quiet-jump-fade.json`:

| Measure | Value |
| --- | --- |
| Return a year, net | +18.1%, against bills' +4.0% |
| Sharpe ratio | +0.55 |
| Sortino ratio | +0.90 |
| Maximum drawdown | 30.6% |
| Deflated Sharpe ratio (1 trial) | 0.766, against the level 0.95 |
| Orders, and orders that filled | 863 and 402 |
| Positions settled, and positions that won | 401 and 172 (43%) |
| Net result on each dollar staked, after the fee | +3.0% ($24,151 on $802,726) |
| Mean return of a position on its cost, unweighted | −2.9% (median −100%) |
| Net result in 2025, and in 2026 | +$45,912, and −$21,761 |
| Fees | 1.54% of the starting capital |

Two checks fail:

- **The deflated Sharpe ratio** is 0.766, under 0.95.
- **StepM** doesn't reject a zero alpha at a family-wise error of 10%.

The excess over bills after costs and tax is positive, and the drawdown is under the 50% cap.

**Did the thesis hold?** Not well enough to count. Its refutation was a net result on each dollar staked at or below 0, or a bankroll that earns at or below bills. Neither happened over the whole sample: each dollar staked earned 3.0% after the fee, and the bankroll earned 18.1% a year. But the whole gain came in 2025. In 2026 the same rule lost $21,761, so the edge, if there was one, didn't last into the second year. The unweighted mean position lost 2.9% of its cost. The dollar result is positive because the stakes were larger, at 5% of a larger bankroll, while the rule was winning in 2025. The harness's bar is right to reject it. No `source` is set, so there is no after-the-source check.

Against `polymarket-btc-daily-quiet-flow-fade`, which fades the takers' flow with the same quiet filter: that unit had fewer positions (108), a higher Sharpe ratio (+1.00) and a smaller drawdown (8.0%). A price jump is a noisier signal of noise flow than a one-sided flow is.

## What it did without

- **No order book.** A side is bought at later taker trades on that side within the hour. The replay recorded 402 fills from 863 requests. The other 461 requests could include skipped repeats. After a jump, the side that fell is the one that takers were selling, so many orders didn't fill. A fill at the quote at the decision could change the result either way.
- **Coinbase, not the resolution source.** The quiet filter reads Coinbase's BTC-USD hourly closes, and the markets resolve on Binance's BTC/USDT. A move inside the hour that came back by the close isn't seen.
- **A short sample.** The daily series starts in March 2025, so the test has 631 days and no crisis window.

The `wanted` entries in the spec list the data that would help.

## Literature

All three sources are already reviewed in `docs/literature/` (`kalshi-makers-takers.md`, `polymarket-mean-reversion.md`, `kalshi-contract-efficiency.md`). This unattended run read no new source, so it opened no literature issue.

## Later trial

**2026-12-27:** `polymarket-btc-daily-quiet-jump-fade-early-exit` is the second trial of this family. It keeps the entry and sells three hours later, and it is rejected too. This unit's record was rerun to count 2 trials, on data to 2026-12-27. The verdict stays rejected. The summary at the top has the new figures, and the tables above keep those of the first run.
