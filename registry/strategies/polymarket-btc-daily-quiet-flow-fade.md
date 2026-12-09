# Fade one-sided taker buying in Polymarket's daily Bitcoin markets, in hours when Bitcoin didn't move

Draw `draw-1209224351`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision.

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
