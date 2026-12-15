# Follow the next Fed meeting's repricing in the day after a statement

Draw `draw-1215195852`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads the `polymarket-prices` dataset, which has prices with no size and no side, so the contract replay can't fill it (`event_contracts.DATASETS`). The draw's ideas all come from the research report on `KALSHI-FED`, so this unit tests the third of them, "A move after the decision", on Kalshi's Fed markets. The hourly horizon fits: the rule acts only in the 24 hours after each statement, hour by hour, and Kalshi's trades give the replay a price at each hour, not Yahoo's bars.

## The claim

In the 24 hours after an FOMC statement, the price of the next meeting's most doubtful threshold moves as the market reads the statement and the press conference. A move of 10c or more from its price before the statement doesn't finish in that day: it keeps going over the next days. So buying the side of the move, as a taker who pays Kalshi's fee, and selling it five days later, earns more than the bill rate on the money staked.

## The mechanism

- **Slow readers.** The statement, the dot plot and the press conference come out within an hour. Bond and futures traders price them at once. Kalshi's Fed markets for the next meeting trade little (`kalshi-fed-bill-lead` found most far orders unfilled), and many of their traders are retail, who read the news later. So the first move after a statement may be only part of the move.
- **Who loses:** the traders who leave quotes at prices from before the statement, or who sell into the first move because it looks large.
- **Why it may fail.** `../literature/kalshi-contract-efficiency.md` finds that momentum rules on Kalshi lose money, because prices already forecast well (it leaves out the Fed markets). `kalshi-momentum` (+0.02) and `kalshi-weekly-vwap-momentum` (+0.07) were rejected. `../literature/informed-trading-prediction-markets.md` says that informed flow comes near news, so the first move may be all of the information, and a taker who follows it buys from no one who is wrong.

## The sources

- **The research report on `KALSHI-FED`, section 8** (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`). Its rule: "look at the next meeting's nearest threshold in the 24 hours after a settlement. If it moves more than 10c, buy the side of the move and hold for five days." Its example is October 2026, when the next threshold's price fell from 70c to 3c over a month. The report read the full history to its `data_through`, so the idea carries hindsight. The spec sets `sample_end: 2026-12-14`, and it states no publication date, so it gets none. No span after the source exists yet, so the `after the source` check can't judge it.
- **Mitts and Ofir (2026),** "From Iran to Taylor Swift: informed trading in prediction markets" (`docs/literature/informed-trading-prediction-markets.md`), on informed flow near news. It argues against the claim.

## What the dependency graph says

The dependency graph has no edge to or from `KALSHI-FED`, because the series has no price (section 4 of the report). This rule uses no edge.

## The rule

Each hour, for Kalshi's Fed decision markets (`KALSHI-FED`):

1. Let *s* be the time of the last FOMC statement at or before the decision (the ticker's `events`, `FOMC-STATEMENT`). Act only when the decision is less than `window` = 24 hours after *s*.
2. The next meeting is the open markets with the earliest close after the decision. Its threshold in doubt is the market whose last trade at or before *s* is nearest 50c (the market id breaks a tie). It needs a trade at or before *s* and a trade in the last `fresh` = 1 hour.
3. The move is its last yes price less its yes price at *s*, in whole cents. When it rose by `move` = 10c or more, buy yes. When it fell by 10c or more, buy no.
4. Buy only a side priced from `low` = 5c to `high` = 95c, with `stake` = 10% of the bankroll, as a taker who pays Kalshi's fee within the hour. Sell it as a taker `hold` = 5 days after the last fill, or hold it to its payout if it settles first.

The replay buys a market at most once, so a meeting gives at most one position. The idea gave no stake. Other Fed rules staked 2% in many markets at once. This rule holds one market for five days about eight times a year, so 10% keeps its mean exposure near the harness's least of 1%.

## The result expected, and what refutes it

Expected: a mean return on each position, after fees, above zero, with most of the gains at the meetings that changed the path, such as September and October 2026. The report's refutation: a mean return after fees at or below 0 over the positions. A return a year at or below bills', or a `rejected` verdict, also counts against it. Fewer than 20 positions would leave the test too small to judge.
