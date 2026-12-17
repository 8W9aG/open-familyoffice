# Fade one-sided taker buying in Polymarket's monthly Bitcoin markets, in hours when Bitcoin didn't move

Draw `draw-1217123354`: an explore draw for an hourly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`event_contracts.DATASETS`). The draw's idea for `POLYMARKET-BTC-MONTHLY`, a touch price from Bitcoin's volatility, needs each market's strike, and the stored series has only condition ids, with no question text (`open_familyoffice/data/markets/polymarket.py`). So this unit trades `POLYMARKET-BTC-MONTHLY`, the draw's suggested series with no hourly strategy yet, with a rule that needs no strike. This thesis was written before any code or any test of this rule.

It is a new trial in the family `kalshi-taker-flow-fade` (`family: kalshi-taker-flow-fade`): its rule fades one-sided taker flow, as that unit and `polymarket-btc-monthly-taker-flow-fade` do. It was chosen knowing the results of those units and of `polymarket-btc-daily-quiet-flow-fade` (Sharpe +1.00, rejected on its deflated Sharpe ratio and its exposure). So its idea is not free of those results, and the family's DSR counts it.

## The claim

In Polymarket's monthly Bitcoin hit-price markets, a burst of one-sided taker buying in hours when Bitcoin's own price barely moved is noise, not news. So the side that takers crowded into in those hours is too dear, and the other side, bought as a taker and held to resolution, earns more than the bill rate after Polymarket's fee.

## The mechanism

Each market asks whether Bitcoin touches one strike within one month. Its fair value moves with Bitcoin's price, its volatility and the time left. So taker flow has two kinds:

- **Informed flow** follows a move in Bitcoin: takers lift the side that the move made more likely. That flow is right, and fading it loses.
- **Noise flow** comes without a move in Bitcoin: takers who chase a round number, a story or a hunch. Bürgi, Deng and Whelan find that takers on Kalshi lose much more than makers. That flow pushes the price away from its value, and the price should come back before or at resolution.

When Bitcoin didn't move, a one-sided burst can't be the first kind. So the other side is cheap. The losers are the takers who crowd one side with no news.

`polymarket-btc-monthly-taker-flow-fade` faded a week of flow in these markets, with no filter on Bitcoin's move, and lost about 25% of each dollar staked. A week of flow mixes both kinds, and most of a week's one-sided flow in a touch market follows Bitcoin's moves. This unit reads only 3 hours of flow, and only when Bitcoin was quiet in them, which is the test that the earlier unit's write-up asked for. `polymarket-btc-daily-quiet-flow-fade` made it on the daily series. This unit asks whether it holds on a second series, whose markets last a month, not a day.

It may fail for these reasons, known before this test:

- A month is long. A side may be cheap at the decision, but Bitcoin's later moves decide a touch, and they can swamp a few cents of mispricing.
- A touch market's value falls with time when Bitcoin is quiet. So in quiet hours, takers who sell yes (buy no) may be right, and the rule's yes buys may lose to the decay.
- The fill is a later taker trade on the side bought, which costs some cents more than the last trade, and Polymarket's taker fee is charged on top.
- The monthly markets trade less in each market than the daily one, so fewer bursts may reach the volume floor.

## The sources

- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD Centre for Economic Research Working Paper WP25/19 (`docs/literature/kalshi-makers-takers.md`). Takers lose much more than makers. Its data end in April 2025, but it gives no single day of publication: its cover is dated July 2025 and its text September 2025. So the spec has no `source`, as for `kalshi-taker-flow-fade` and `polymarket-btc-daily-quiet-flow-fade`, and no after-the-source split is made.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: naive contrarian rules on Kalshi lose. It tests no order-flow rule.
- The write-ups of `polymarket-btc-monthly-taker-flow-fade` and `polymarket-btc-daily-quiet-flow-fade`.
- The research report on `POLYMARKET-BTC-MONTHLY` (`docs/tickers/POLYMARKET-BTC-MONTHLY.md`, `data_through: 2026-12-15`) was read for the series' description only (sections 1, 4 and 8). Its section 4 finds the price bands about as calibrated as their prices say. The rule is not one of its ideas.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The dependency graph has no edge to or from `POLYMARKET-BTC-MONTHLY` (`registry/graphs/all.json`, and section 4 of the report), because the series has no single price. The rule uses no edge. Its signal, Bitcoin's own hourly move, is part of what the market prices, not a lead found by the graph.

## The rule

Each hour, at the hour, in UTC:

1. Read Coinbase's hourly closes of BTC-USD (`coinbase-exchange`), as known then. Bitcoin is quiet when its log move over the last `lookback` = 3 hours is at most `quiet` = 0.5 times σ√3, where σ² is the mean squared hourly log return of the last `days` = 7 days (168 returns). With any of those hours missing, or no move, it isn't quiet, and the rule buys nothing.
2. When Bitcoin is quiet, for each open market that closes within `days_to_close` = 30 days: add the contracts that takers bought on yes and on no in the last 3 hours.
3. With at least `min_volume` = 1,000 contracts, and an imbalance (yes − no) / (yes + no) of `imbalance` = 0.7 or more in size, which is 85% or more on one side, buy the other side, but only when the last traded yes price is from `low` = 15c to `high` = 85c.
4. Each order spends `stake` = 2% of the bankroll, as a taker who pays Polymarket's fee, filled at later taker trades on that side within the hour. The replay buys a market at most once, and holds the contract to its resolution.

The benchmark is cash. The parameters are those of `polymarket-btc-daily-quiet-flow-fade`, except the stake, which is the 2% of `polymarket-btc-monthly-taker-flow-fade`, because a monthly event has dozens of strikes open at once, and the 30-day window of that unit. They were set before any test, and there is one trial.

## The result expected, and what refutes it

Expected: a return a year above bills', with the side bought winning more often than its price says, net of the fee.

Refuted: a return a year at or below bills', or a mean return of a position on its cost, after the fee, at or below 0.
