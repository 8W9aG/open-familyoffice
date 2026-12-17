# Fade a jump in Polymarket's daily Bitcoin market when Bitcoin itself didn't move

Draw `draw-1217001645`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. It is a new unit, not a revision. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, which has prices with no size or side, so the contract replay can't fill it. The Polymarket Bitcoin monthly markets name no strike in their stored data, so a touch-price rule can't be tested yet. This unit uses `POLYMARKET-BTC-DAILY`, the draw's third suggestion, with Coinbase's hourly Bitcoin bars as the signal. Before this thesis, only the summaries of these units were read: `polymarket-btc-daily-quiet-flow-fade` (Sharpe +1.00, rejected), `polymarket-btc-daily-fair-value` and its revision (both rejected), `polymarket-btc-daily-final-hours-favourites` (rejected), `kalshi-hourly-jump-fade` (rejected) and `kalshi-jump-fade-maker` (rejected). No price or payout of a daily market was read for this unit.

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
