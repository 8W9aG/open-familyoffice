# Buy the side of the Fed threshold in doubt that a month's move in bill yields favours, in the meeting's last week

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1216151357` (explore, prediction markets, daily). This unit is a revision of `kalshi-fed-bill-lead`, so its spec names `family: kalshi-fed-bill-lead`. The idea is from section 8 of the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), so it carries hindsight and counts as a trial in that family.

## In brief

- **Claim:** In a Fed meeting's last week, the side of the threshold in doubt that a month's bill-yield move favours wins more often than its price says.
- **Rule:** After DTB3 moves 15 basis points in 28 days, buy that side of each meeting's threshold nearest 50c, at 15c to 85c, within 7 days of the decision, with 5% of the bankroll.
- **Result:** Sharpe +0.27 and +4.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.9%; rejected.

## The claim

In the last week before an FOMC decision, take the one Kalshi Fed threshold of the meeting whose last price is nearest 50c. The side of it that the last 28 days' move in the 3-month Treasury bill yield favours earns more than bills after Kalshi's fee. A rise of the yield favours yes ("the upper bound is above the threshold"), and a fall favours no.

## The mechanism

- **The bill market prices the policy path first.** A 3-month bill yield is close to the mean policy rate expected over the next three months. Dealers, money funds and banks trade bills in billions each day, and they reprice them within minutes of each data release and Fed speech.
- **Most Fed thresholds are not in doubt.** Section 4 of the report finds that, a day before the decision, 161 settled markets traded at 10c or less and 257 at 90c or more, and only 9 between. A favourite above 90c won every time. So a rule that buys every threshold, as `kalshi-fed-bill-lead` did, stakes mostly on prices that a bill move can't change. The threshold nearest 50c is the one market of each meeting that news can still move.
- **The last week has more trades.** `kalshi-fed-bill-lead` bought markets 30 to 100 days from the decision, and 1,227 of its 1,292 orders found no later taker trade to fill them. A market in its last week trades more, so more orders should fill, and the test can say more.
- **Who loses:** Kalshi traders who keep a quote set before the month's news, and takers who trade at it.
- **Why it may fail:** by the last week, the bill market and the Fed's own guidance have usually told everyone the decision. The doubt that is left is about the statement or about a surprise, and a month's bill move says little about either. Diercks, Katz and Wright (2026) find Kalshi's Fed prices at least as good as fed funds futures. `kalshi-fed-bill-lead` earned nothing over bills.

## The sources

- **Main source:** the research report on `KALSHI-FED`, section 8, "Thresholds in doubt only" (`docs/tickers/KALSHI-FED.md`). It read the full history to `data_through: 2026-12-14`, so the spec sets `source` with `sample_end: 2026-12-14`. The span after that date is out of sample, and it is almost empty.
- **Diercks, Katz and Wright (2026),** "Kalshi and the Rise of Macro Markets", FEDS 2026-010, dated February 12, 2026, as cited by `kalshi-fed-bill-lead`. It argues against the claim.
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?" (`docs/literature/prediction-market-calibration.md`): far from expiry, few traders correct a price.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one. The bill yield is read as a signal, not through the graph.

## The exact rule

At 00:00 UTC each day:

- **The signal:** the last value of FRED's `DTB3` known at the decision, less its last value at or before 28 days (`lookback: 28`) before that value's date, in percentage points. Yes after a rise of `move: 0.15` points or more, no after a fall of 0.15 points or more. Else buy nothing.
- **The meetings:** the open `KALSHI-FED` markets with a threshold in their id that close within `days_to_close: 7` days. A meeting is the markets that close on one UTC day.
- **The threshold in doubt:** for each meeting, the market whose last trade is nearest 50c in whole cents. The market id breaks a tie.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. A later day can pick another threshold of the same meeting, when its price moves nearer 50c.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The signal (`lookback`, `move`) and the band are those of `kalshi-fed-bill-lead`. The 7-day window and the 5% stake are those of `kalshi-payrolls-two-year-yield`, the daily rule of the same kind on payrolls. One market a meeting at 5% stakes less than the parent's many markets at 2%.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains from several meetings, not from one.

Refuted, as the report states, by a mean excess over bills at or below 0, or by fewer than 40 settled positions. A `rejected` verdict also refutes it. There were about 45 meetings from 2021 to 2026, and a 0.15-point bill move in 28 days happened mostly in 2022 and 2023 and in the cuts of 2024 and 2025. So the rule may well hold fewer than 40 positions, and the test has little power.

## The test

`uv run python scripts/backtest.py kalshi-fed-doubt-bill-lead --family` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and the earlier `FED` series), from 4 July 2021 to 16 December 2026, with FRED's DTB3 read as known at each decision. It reran `kalshi-fed-bill-lead` too, whose record now counts 2 trials. Its verdict stays `rejected`. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_doubt_bill_lead.py`, and its tests are in `tests/test_kalshi_fed_doubt_bill_lead.py`. It is one trial.

## The result

**Rejected.** The bankroll earned +4.5% a year against bills' +3.7% a year: a total of +26.9% against bills' +22.1%. Its Sharpe ratio was +0.27 and its drawdown 2.9% (`backtests/kalshi-fed-doubt-bill-lead.json`). The deflated Sharpe ratio is 0.73 against the level of 0.95, over 2 trials, and StepM doesn't reject.

The thesis is refuted by its own test: the rule held 4 positions, far fewer than 40. A 28-day bill move of 0.15 points with a meeting in its last week came at only 4 meetings in five years. Of 12 orders, 4 filled, one for each meeting. The replay gave a day's unfilled order again on the next day. $8,161 was staked, with $397 of fees.

| Meeting | Threshold in doubt | Side | Yes price at the order | Net |
|---|---|---|---|---|
| June 2022 | above 1.50% | yes | 17c to 80c | +$1,270 |
| March 2023 | above 4.75% | no | 79c | −$3,050 |
| September 2024 | above 5.00% | no | 43c to 77c | +$7,068 |
| September 2025 | above 4.00% | no | 85c | −$857 |

The net is +$4,431, and the one 50-basis-point cut of September 2024 gives all of it. In March 2023 the bills fell with the bank failures, but the Fed still hiked. In September 2025 the rule bought no at 15c against a cut that the market already priced. So a bill move chose the side well once in four times when the market was in doubt. That is no evidence of a lag.

**After the source.** The report's `data_through` is 14 December 2026, so only 2 days are after it, too few to judge.

## What it had to do without

- **Few meetings with a bill move.** The 0.15-point move in 28 days happens mostly in fast hiking or cutting cycles. The rule is out of the market at almost every meeting, so five years of data give 4 positions.
- **No order book.** An order fills only at later taker trades on its side. The replay recorded 4 fills from 12 requests. The other 8 requests could include skipped repeats. The fills came at prices up to a day old.
- **Bills as a proxy for the policy path.** A 3-month bill yield prices the mean rate over three months, not one meeting. Fed funds futures, already `wanted` by `kalshi-fed-bill-lead`, price each meeting.

## Literature

Each source the thesis cites is covered: the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`), Diercks, Katz and Wright (2026) by #1321, and Page and Clemen (2013) by `docs/literature/prediction-market-calibration.md`. No new issue was opened.
