# Bet on one more Fed hike after a hike, in Kalshi's Fed markets

## The claim

When the Fed starts or continues a hiking phase, Kalshi's Fed markets price one more hike too low. After a meeting that the markets priced as a hike, the yes side of the next threshold up, at each of the next two meetings, wins more often than its price when it trades from 20c to 60c. So buying that yes side as a taker, who pays Kalshi's fee, and holding it to its payout earns more than bills on the money staked.

## The mechanism

- **Slow updates in a new regime.** A hike after a long hold, or a run of hikes, changes the rate path. Traders who anchor on the old path, or who think that a hike is the last one, sell the next hike too cheaply. The write-up of `kalshi-fed-far-favourites` found this in 2022: 10 of its 15 losses were the no side of a threshold that the Fed then passed. The research report on `KALSHI-FED` saw the markets settle to hikes again in September and December 2026.
- **Who loses:** the traders who sell "one more hike" in the weeks after a hike, at a price that the hikes that follow do not support.
- **Why it may fail.** Policy rates move in runs, but the markets know that. `../literature/kalshi-contract-efficiency.md` finds that contrarian and momentum rules on Kalshi lose money, because the prices already forecast well (it leaves out the Fed markets). `../literature/prediction-market-calibration.md` finds that far from resolution, prices underprice favourites, and the side bought here is not a favourite. The gain may come from 2022 alone, when the hikes came faster than any forecast.

## The sources

- **The research report on `KALSHI-FED`, section 8** (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`). Its rule: "after a meeting settles to a hike, look at the next threshold up for the next two meetings. When it trades from 20c to 60c, buy yes as a taker and hold it to settlement." Its sources are the `kalshi-fed-far-favourites` write-up and `../literature/prediction-market-calibration.md`. The report read the full history to its `data_through`, so the idea carries hindsight, and the 2022 losses that suggested it are in the sample. The spec sets `sample_end: 2026-12-14`. The report states no publication date, so the spec gets none. No span after the source exists yet, so the `after the source` check can't judge it.
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?" (`docs/literature/prediction-market-calibration.md`), on prices far from resolution.
- **Bixhili (2026),** "Contract-level informational efficiency in prediction markets" (`docs/literature/kalshi-contract-efficiency.md`), which argues against any price rule.

## What the dependency graph says

The dependency graph has no edge to or from `KALSHI-FED`, because the series has no price (section 4 of the report). This rule uses no edge.

## The rule

Each day at 00:00 UTC, for Kalshi's Fed decision markets (`KALSHI-FED`):

1. **A meeting** is the markets with a threshold in their id that close on one UTC day. So the two event tickers of July 2022 are one meeting.
2. **A meeting's level** is the highest threshold whose last trade, at the last decision before the meeting closed, is 50c or more. That decision is at 00:00 UTC on the day of the statement, so the level is the market's price of the decision some hours before it, not the settlement. The step can't read a settlement: the replay hides each payout until the market settles, and a Fed market closes some minutes before the statement. Section 4 of the report finds that a market at 90c or more a day before won every time.
3. **A hike** is a meeting whose level is above the level of the meeting before it.
4. **The window.** When the last meeting that closed was a hike, the rule acts until the next meeting closes. The target threshold is the lowest threshold above the hike's level. At each of the two meetings that close next, it reads that threshold's market.
5. **The order.** When the market's last yes trade is from `low` = 20c to `high` = 60c, buy yes with `stake` = 10% of the bankroll, as a taker who pays Kalshi's fee. Hold it to its payout.

The replay buys a market at most once, so a hike gives at most two positions. The idea gave no stake. The rule holds at most two markets for one to three months after each of about 13 hikes, so 10% keeps its mean exposure above the harness's least of 1%.

## The result expected, and what refutes it

Expected: a return on each dollar staked, after fees, above bills over the wait, with gains in 2023 and 2026 as well as 2022. The report's refutation: a return on the money staked after fees at or below bills over the wait, or a gain from 2022 alone. A `rejected` verdict also counts against it. Fewer than 15 positions leave the test too small to judge.
