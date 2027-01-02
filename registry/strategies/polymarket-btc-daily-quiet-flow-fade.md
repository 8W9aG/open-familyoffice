# Fade one-sided taker buying in Polymarket's daily Bitcoin markets, in hours when Bitcoin didn't move

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1209224351`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision.

## In brief

- **Claim:** One-sided taker buying in Polymarket's daily Bitcoin markets, while Bitcoin is quiet, leaves the other side cheap.
- **Rule:** Each hour, when Bitcoin barely moved in 3 hours and 85% of the takers' contracts bought one side, buy the other side with 5% of the bankroll.
- **Result:** Sharpe +1.02 and +17.4% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 7.9%; rejected.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, a burst of one-sided taker buying in hours when Bitcoin's own price barely moved is noise, not news. So the side that takers crowded into in those hours is too dear, and the other side, bought as a taker and held to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Each market is a binary option on Bitcoin's price at noon New York time against its price at noon the day before. Its fair value moves with Bitcoin. So taker flow has two kinds:

- **Informed flow** follows a move in Bitcoin: takers lift the side that the move made more likely. That flow is right, and fading it loses.
- **Noise flow** comes without a move in Bitcoin: takers who chase a story, a hunch or the last day, as in Bürgi, Deng and Whelan's finding that takers on Kalshi lose much more than makers. That flow pushes the price away from the value that Bitcoin's price gives, and the price should come back.

When Bitcoin didn't move, a one-sided flow can't be the first kind. So the other side is cheap. The losers are the takers who crowd one side with no news.

`polymarket-btc-monthly-taker-flow-fade`, the only Polymarket unit with a "paper trade" verdict, fades a week of one-sided flow in the monthly markets. Its own `wanted` entry asks for Bitcoin's price beside the flow, "a test of whether flow that follows a move in Bitcoin is informed and flow that doesn't is not". This unit makes that test, on the daily series, at the hourly horizon. It was chosen knowing that unit's result, so its idea is not free of that result.

It may fail for these reasons, known before this test:

- The daily markets are short. A side may be cheap, but the move back may come too late, or never, within one day.
- The fill is a later taker trade on the side bought, which costs some cents more than the last trade, and Polymarket's taker fee is charged on top.
- A quiet Bitcoin hour doesn't rule out news that hasn't reached the price yet, such as a release minutes away. Then the flow is informed after all.
- `polymarket-btc-daily-fair-value` and its revision were rejected: the market's price was a better chance than a model from Bitcoin's price. The market may be efficient enough that no flow rule earns its fee.

## The sources

- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD Centre for Economic Research Working Paper WP25/19 (`docs/literature/kalshi-makers-takers.md`). Takers lose much more than makers. Its data end in April 2025, but it gives no single day of publication: its cover is dated July 2025 and its text September 2025. So the spec has no `source`, as for `kalshi-taker-flow-fade` and `polymarket-btc-monthly-taker-flow-fade`, and no after-the-source split is made.
- `polymarket-btc-monthly-taker-flow-fade`'s write-up and its `wanted` entry for Bitcoin's price.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: naive contrarian rules on Kalshi lose. It tests no order-flow rule, so this unit is a test it didn't make.

This unattended run searched no web. It rests on the pages above only.

## The exact rule

- **Markets:** each market of `POLYMARKET-BTC-DAILY`. Yes is "Up". The end is noon New York time on the UTC date of the recorded close, and the start is noon New York time on the day before. A market with a recorded close before 12:00 UTC is skipped (as in `polymarket-btc-daily-fair-value`).
- **When:** each hour on the hour, from `lookback` hours after the start to 1 hour before the end.
- **Flow:** the market's trades in the last `lookback` = 3 hours. Y is the contracts that takers bought on yes, and N those on no. With at least `min_volume` = 1,000 contracts, the imbalance is (Y − N) / (Y + N).
- **Quiet:** Coinbase's hourly closes of `BTC-USD`, each known at the end of its hour. σ is the root mean square of the last `days` × 24 = 168 hourly log returns. Bitcoin is quiet when its log move over the last `lookback` hours is at most `quiet` = 0.5 × σ × √`lookback` in size. When an hour of the 169 is missing, the rule doesn't trade.
- **Trade:** when Bitcoin is quiet and the imbalance is 0.7 or more (85% of the contracts on yes), buy no. When it is −0.7 or less, buy yes. Only when the last traded yes price is from `low` = 15c to `high` = 85c.
- **Size:** `stake` = 5% of the bankroll per market, as a taker who pays Polymarket's fee. The replay buys a market at most once, and holds it to its resolution.
- **Benchmark:** cash (bills).

## The result expected, and what refutes it

Expected: a Sharpe ratio above bills, with the side bought winning more often than its price says, net of the fee.

Refuted: a return a year at or below bills', or a hit rate at or below the average price paid plus the fee. A result that only holds without the quiet filter would also refute the mechanism, but that is not tested here, because it would be a second trial.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-quiet-flow-fade`, once, with the parameters above. It is the unit's only trial. The contract replay decides each hour, fills each order as a taker at later trades within the hour, charges Polymarket's fee, and holds each position to its payout. Idle cash earns the three-month bill rate.

## The result

**Rejected**, from 2025-03-16 to 2026-12-05 (630 days), in `backtests/polymarket-btc-daily-quiet-flow-fade.json`:

| Measure | Value |
| --- | --- |
| Return a year, net | +17.3%, against bills' +4.0% |
| Sharpe ratio | +1.00 |
| Sortino ratio | +1.83 |
| Maximum drawdown | 8.0% |
| Deflated Sharpe ratio (1 trial) | 0.921, against the level 0.95 |
| Orders, and orders that filled | 182 and 108 |
| Positions that won | 65 of 108 (60%) |
| Mean return of a position on its cost, after the fee | +16.6% (median +33.5%) |
| Fees | 0.55% of the starting capital |
| Mean gross exposure at each day's mark | 0.06% |

Two checks fail:

- **The deflated Sharpe ratio** is 0.921, under 0.95. 630 days and 108 positions aren't enough to tell a Sharpe ratio of 1 from luck with that confidence, given the fat lower tail (a tail exponent of 0.71).
- **The position check:** the mean exposure at each day's 00:00 UTC mark is 0.06%, under the 1% floor. A position here lives for less than a day, from an hour in the US day to the next noon in New York, and the replay marks it once a day. So the mark rarely sees one. The check reads this as "it held almost nothing". That is true of the capital in use: 108 positions of about 5% for some hours each is a small part of the bankroll's time.

StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over bills after costs is positive.

**Did the thesis hold?** In part. Its refutation was a return at or below bills', or a hit rate at or below the price paid plus the fee. Neither happened: the side bought won 60% of the time, and each position earned 16.6% on its cost after the fee. So the side against quiet-hour flow was cheap in this sample. But the evidence is too thin for the harness's bar, and the test didn't separate quiet-hour flow from all flow. That comparison would be a second trial, and the thesis said it wouldn't be run here. No `source` is set, so there is no after-the-source check.

## What it did without

- **No order book.** A side is bought at later taker trades within the hour. The replay recorded 108 fills from 182 requests. The other 74 requests could include skipped repeats. Those are the orders that went against the flow, which takers weren't buying.
- **Coinbase, not the resolution source.** The quiet filter reads Coinbase's BTC-USD, and the markets resolve on Binance's BTC/USDT. In an hour their moves are nearly the same.
- **A short sample.** The daily series starts in March 2025, so the test has 630 days and no crisis window.

The `wanted` entries in the spec list the data that would help.

## Literature

Both sources are already reviewed in `docs/literature/` (`kalshi-makers-takers.md`, `kalshi-contract-efficiency.md`). This unattended run read no new source, so it opened no literature issue.
