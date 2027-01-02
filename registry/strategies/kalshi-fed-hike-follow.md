# Bet on one more Fed hike after a hike, in Kalshi's Fed markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** After a Fed hike, Kalshi's Fed markets price one more hike too low.
- **Rule:** After a statement that raised the funds rate, buy yes at 20c to 60c in the next two meetings' market that pays on another hike, with 10% of the bankroll.
- **Result:** Sharpe -0.17 and +3.3% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 5.7%; rejected.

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

1. **The funds rate.** The daily effective federal funds rate is FRED's 3-month Treasury yield (`DGS3MO`) less FRED's `T3MFF`, which is that yield less the funds rate, on each day that has both, as known then. Both series are registered, and the funds rate itself is not.
2. **A hike.** Let *s* be the last FOMC statement at or before the decision (the ticker's `events`, `FOMC-STATEMENT`). The statement was a hike when the rate on the first day after *s*'s UTC day is `rise` = 0.15 points or more above the rate on the last day up to it. The Fed's new rate takes effect the day after a statement, and the funds rate moves by about the 0.25 of a hike, so a jump of 0.15 is a hike and the drift of a normal day is not.
3. **The window.** After a hike, the rule acts until the next statement. The step can't read a market's settlement, because the replay hides each payout until the market settles, so it reads the decision from the funds rate.
4. **The target.** At each of the `meetings` = 2 meetings that close next (the markets with a threshold in their id that close on one UTC day), the target is the market of the lowest threshold above the new rate. A market pays yes when the rate's upper bound is above its threshold, and the upper bound is the first multiple of 0.25 above the funds rate. So this market pays when the Fed hikes again by then.
5. **The order.** When the target's last yes trade is from `low` = 20c to `high` = 60c, buy yes with `stake` = 10% of the bankroll, as a taker who pays Kalshi's fee. Hold it to its payout.

The replay buys a market at most once, so a hike gives at most two positions. The idea gave no stake. The rule holds at most two markets for one to three months after each of about 13 hikes, so 10% keeps its mean exposure above the harness's least of 1%.

## The result expected, and what refutes it

Expected: a return on each dollar staked, after fees, above bills over the wait, with gains in 2023 and 2026 as well as 2022. The report's refutation: a return on the money staked after fees at or below bills over the wait, or a gain from 2022 alone. A `rejected` verdict also counts against it. Fewer than 15 positions leave the test too small to judge.

## The test

`uv run python scripts/backtest.py kalshi-fed-hike-follow` replayed the rule day by day on every `KXFED` and `FED` market from July 2021 to 16 December 2026, with the funds rate from FRED as known each day (`backtests/kalshi-fed-hike-follow.json`). This is the family's first trial.

## The result

**Rejected.** The bankroll made +3.3% a year against bills' +3.7%, with a Sharpe ratio of -0.17 and a drawdown of 5.7%. The deflated Sharpe ratio was 0.35, and the excess over bills after costs and tax was below zero.

- **13 hikes, 7 positions.** The funds rate found every hike of 2022, 2023 and 2026, three days after each statement. The rule gave 141 orders, and 7 filled, in 7 markets. The markets were thin, so a 10% order filled only $3,306 in all, with $148 of fees.
- **No trade in 2022.** After each of the seven hikes of 2022, the next hike was already priced at 92c to 99c at both meetings, above the 60c limit. Each of those markets paid. So the 2022 losses of `kalshi-fed-far-favourites` came from thresholds further away, not from the next hike.
- **2023 and 2026 decided the result.** The positions, by the market's payout:

  | Market | Hike that it followed | Return on its cost | Net |
  |---|---|---|---|
  | `FED-23MAY-T5.00` | 22 March 2023 | +152% | +$242 |
  | `FED-23JUN-T5.00` | 22 March 2023 | +81% | +$213 |
  | `FED-23JUN-T5.25` | 3 May 2023 | -100% | -$1,880 |
  | `FED-23JUL-T5.25` | 3 May 2023 | +266% | +$73 |
  | `FED-23SEP-T5.50` | 26 July 2023 | -100% | -$6 |
  | `FED-23NOV-T5.50` | 26 July 2023 | -100% | -$392 |
  | `KXFED-26OCT-T4.00` | 16 September 2026 | -100% | -$579 |

  3 of 7 won. The mean return of a position was +14%, but the money staked lost 70%, because the largest fill was the June 2023 market, when the Fed skipped. After the last hike of a cycle, in July 2023, "one more hike" lost at both meetings. After September 2026, the October hold lost.
- **The thesis didn't hold.** The return on the money staked, -70% after fees, is far below bills over the wait, which is the report's own refutation. The gain doesn't come from 2022, because the rule never traded in 2022. But 7 positions are fewer than the 15 that the thesis needs to judge the claim, so the test can't show that the bias is absent. It shows only that this rule lost money.
- **After the source.** The source's sample ends on 2026-12-14, and two days follow it, so the `after the source` check can't judge it. The December 2026 hike opened a new window: its targets traded at 65c (January 2027) and 87c (March 2027), above the band, on 12 December.

## What it had to do without

- **The settlement.** The step can't read a market's payout, so it reads the decision from FRED's funds rate, three days after each statement. FRED's target range (`DFEDTARU`) is not registered, so the rate is the 3-month yield less `T3MFF`.
- **Quotes.** The `kalshi` dataset holds trades and no order book. 134 of 141 orders found no later trade to fill at. The fills are at later trade prices, not at the ask.
- **A long sample.** Kalshi's Fed markets start in July 2021, and 2021 had 347 trades. The sample holds one hiking cycle and the start of a second.

## Literature

The thesis cites only pages in `docs/literature/` and the research report, so no literature issue was opened.
