# Buy the side of the Fed threshold in doubt that an equal move at each meeting implies

Draw `draw-1227182206` (revise, prediction markets, daily, revising `kalshi-fed-doubt-bill-spread`). This unit is a new trial in the `kalshi-fed-bill-lead` family, so its spec names `family: kalshi-fed-bill-lead`. The choice of the threshold in doubt comes from section 8 of the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`). I also read the results of all five earlier members before I wrote this. So this revision carries hindsight, as they did. This thesis was committed before any code was written or any backtest was run.

## In brief

- **Claim:** The equal move at each Fed meeting that `T3MFF` prices picks the side of the threshold in doubt that beats bills after fees.
- **Rule:** For each meeting within 60 days, buy that side of the threshold nearest 50c at 15c to 85c, with 5% of the bankroll, and hold it to its payout.
- **Result:** Sharpe +0.45 and +5.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 8.9%; rejected.

## The claim

The three-month Treasury yield less the federal funds rate (`T3MFF`) gives the pace of policy that bills price, as an equal move at each FOMC meeting in the next 90 days. That pace gives an implied rate after each meeting. For each meeting that closes within 60 days, take the Kalshi threshold whose last price is nearest 50c. The side of it on which the implied rate falls earns more than bills after Kalshi's fee.

## The mechanism

- **What failed in `kalshi-fed-doubt-bill-spread`.** It turned `T3MFF` into a direction only: yes above +0.125, no below −0.125. It never read where the threshold is. When bills price one cut and the doubt is about a second cut, a direction says no at every threshold. It also bought nothing while the spread was small, and it held 22 positions, under the floor of 40.
- **What this revision changes.** It keeps the same series and turns it into a level for each meeting. A three-month bill's yield is about the mean of the policy rate over its 90 days. A move at a meeting `L` days away is in `(90 − L)/90` of those days. So if each meeting in the 90 days brings the same move, that move is `T3MFF` divided by the sum of these shares. The rate after the second meeting is then two moves from the rate now.
- **How it differs from the two later members.** `kalshi-fed-doubt-bill-path` and `kalshi-fed-doubt-bill-forward` price the next meeting only, and give it the whole move. When bills price a steady run of cuts, that reads too much into the first meeting. This rule shares the move out, and it can also trade the meeting after.
- **More positions.** Two meetings are often within 60 days, so most meetings can be bought at two stages of their life. The rule takes a side at every one, however small the spread is.
- **Who loses:** Kalshi traders who price each meeting from headlines, and leave the later meeting's thresholds at old prices when bills move.
- **Why it may fail:** Diercks, Katz and Wright (2026) find Kalshi's Fed prices at least as good as fed funds futures, which price a meeting better than bills do. The equal pace is an assumption: a hold and then a cut has the same `T3MFF` as two smaller cuts. `T3MFF` also holds a term premium and the difference between two yield conventions, and nothing here cancels them. The rule multiplies an error in the spread by up to 1.8 at the second meeting. At the first it multiplies it by 0.7 to 2.6, and by more when the meeting is further away. So 7 basis points of error can become the 12.5 that decide the side. All five earlier members were rejected.

## The sources

- **Main source:** the research report on `KALSHI-FED`, section 8, "Thresholds in doubt only" (`docs/tickers/KALSHI-FED.md`). It read the full history to `data_through: 2026-12-14`, so the spec sets `source` with `sample_end: 2026-12-14`.
- **Diercks, Katz and Wright (2026),** "Kalshi and the Rise of Macro Markets", FEDS 2026-010, dated 12 February 2026 (#1321). It argues against the claim.
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?" (`docs/literature/prediction-market-calibration.md`): prices are pulled toward 50c far from expiry. That favours a rule which takes a side there.

The conversion from the spread to a move at each meeting is arithmetic, not a result from a source.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, with each FRED series as known then:

- **The rate now:** the effective funds rate is `DGS3MO` less `T3MFF`, on the last day that has both. The upper bound of the target is that rate rounded up to the next multiple of 0.25.
- **The spread:** `T3MFF` on that same day.
- **The meetings ahead:** the scheduled FOMC statements after the decision, from the `fomc.statement` calendar that `KALSHI-FED` names as its events. The Fed publishes a year's schedule before the year starts.
- **The pace:** the spread divided by the sum of `(90 − L)/90` over each statement that is `L` days away, with `L` under `quarter: 90`.
- **The implied rate:** a market belongs to the first statement at or after its close. For the `k`-th statement ahead, the implied rate is the upper bound now plus `k` times the pace.
- **The threshold in doubt:** for each UTC day on which markets with a threshold close within `days_to_close: 60` days, the market whose last trade is nearest 50c in whole cents. The market id breaks a tie.
- **The side:** yes when the implied rate is 0.125 or more above the threshold, else no, as in `kalshi-fed-doubt-bill-path`.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

All parameters were chosen before the test and are not searched. The 60 days come from the calendar alone: beyond them, an error in the spread is multiplied by up to 2.9 at the second meeting, and later by more than 4. I counted days between meetings and closes for this, and read no price and no payout. The band, the stake, the side and the choice of the threshold are those of the earlier members.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains from several meetings in more than one year, and at least 40 settled positions.

Refuted by a mean excess over bills at or below 0, by fewer than 40 settled positions (the report's floor), or by a `rejected` verdict. The window holds that of `kalshi-fed-doubt-bill-forward`, whose Sharpe ratio was the family's best. So a gain here is not independent evidence. The write-up must give the positions at the second meeting ahead on their own, because no earlier rule of this form took them.

## The test

`uv run python scripts/backtest.py kalshi-fed-doubt-bill-pace` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and `FED`), from 4 July 2021 to 27 December 2026 (2,003 daily periods). It read each FRED series as known at each decision. It is one trial, the sixth of the family. Nothing in the rule changed after the run. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_doubt_bill_pace.py`, and its tests are in `tests/test_kalshi_fed_doubt_bill_pace.py`.

The five earlier members were rerun as of their own records' times. They now count 6 trials, and all five stay `rejected`.

## The result

**Rejected.** The bankroll earned +5.6% a year (+34.7% in total) against bills' +3.7% a year (+22.3%), with 4.9% volatility (`backtests/kalshi-fed-doubt-bill-pace.json`). Its Sharpe ratio was +0.45, its Sortino ratio +0.61 and its drawdown 8.9%. These returns are net of costs and before UK tax. The deflated Sharpe ratio is 0.421 against the level of 0.95, over 6 trials, and StepM doesn't reject. The monthly Sharpe gap over bills, after UK tax, is +0.087, with a one-sided p of 0.25 over 66 months.

**The thesis is refuted by its own test.** One of its three tests failed: the verdict is `rejected`. The other two passed. The mean excess over bills is above 0, and 53 positions settled, over the floor of 40. `kalshi-fed-bill-lead` settled 61, and the four members after it fell short of that floor.

**The change did what it was made to do, but the added positions are small.** Of 1,296 orders in 68 markets, 54 filled, at 36 settled meetings and one open one. The table splits the settled positions by the meeting ahead at the first fill. "Expected wins" is the sum of the mean costs with fees, which is what the prices implied.

| Meeting ahead | Settled positions | Won | Expected wins | Staked | Net after fees |
|---|---|---|---|---|---|
| The next | 12 | 10 | 8.9 | $40,701 | +$9,086 |
| The one after | 41 | 21 | 22.9 | $24,928 | +$1,131 |
| Both | 53 | 31 | 31.8 | $65,629 | +$10,218 |

- **The second meeting shows no edge.** This is the split that the thesis asked for. The rule won 21 of 41 there, below what the prices implied. Its small gain comes from the sizes of the fills, not from the choice of side.
- **One position is most of the gain.** July 2022, "no" above 2.50%, gave +$8,374, which is 82% of the net gain. `kalshi-fed-doubt-bill-path` won on the same threshold and side, from the same day.
- **Over all positions, the side is no better than the price.** 31 of 53 won, against 31.8 expected.
- **The gain came early.**

| Closed in | Settled positions | Won | Net after fees |
|---|---|---|---|
| 2022 | 14 | 6 | +$9,600 |
| 2023 | 10 | 7 | +$3,262 |
| 2024 | 9 | 5 | −$2,723 |
| 2025 | 10 | 6 | −$914 |
| 2026 | 10 | 7 | +$993 |

- **The equal pace failed where the Fed moved in one large step or changed course.** September 2024, "yes" above 5.00%, lost $6,522. The Fed cut by 50 basis points there, and the rule's implied cut was under 37.5. September 2025, "yes" above 4.25%, lost $2,511: the implied cut was under 12.5 over two meetings, and the Fed cut by 25.
- **The fills are uneven.** 23 of the 54 positions cost less than $150 each, and only 7 cost more than $5,000. So 53 settled positions hold far less evidence than their number suggests.

The splits by year and by size were made after the test, so they describe the result and are not evidence.

**After the source.** The report's `data_through` is 14 December 2026, so 13 periods are after it, under the 36 needed to judge.

## What it had to do without

- **A price of each meeting.** One spread can't say which meeting a move belongs to, so the rule had to assume an equal pace. Fed funds futures (`ZQ`) price each meeting itself, and are under `wanted`.
- **Trades in the later meeting.** From 43 to 60 days before the close, few takers trade the threshold in doubt. The 41 settled positions there cost $608 on average, against a stake of about $5,000 to $6,500.
- **No order book.** An order fills only at later taker trades on its side, so the fills say nothing about the spread.

A further revision of this family that reads bills has little left to test. All six members read a direction or a level from a bill yield, in different windows. None beats Kalshi's price by more than luck allows. `ZQ` is the input that would change the question.

## Literature

Each source that the thesis cites is covered: the research report is `docs/tickers/KALSHI-FED.md`, Diercks, Katz and Wright (2026) is #1321, and Page and Clemen (2013) is `docs/literature/prediction-market-calibration.md`. No new literature issue was opened.
