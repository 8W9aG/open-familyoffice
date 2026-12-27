# Buy the side of the Fed threshold in doubt that the gap between three-month and one-month bills favours

Draw `draw-1227040759` (revise, prediction markets, daily, revising `kalshi-fed-doubt-bill-path`). This unit is a new trial in the `kalshi-fed-bill-lead` family, so its spec names `family: kalshi-fed-bill-lead`. The choice of the threshold in doubt comes from section 8 of the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), so this revision carries hindsight, as its parent did. This thesis was committed before any code was written or any backtest was run.

**Amended before any test.** The first version read a two-month yield, `DGS2MO`. FRED has no such series, so the first run stopped at the pull, before the replay, and gave no result. This version reads the three-month yield, `DGS3MO`, and its window ends at 25 days, not 18. The claim, the band, the stake and the choice of the threshold are the same.

## In brief

- **Claim:** From 42 to 25 days before a Fed meeting, the side of the threshold in doubt on which the rate implied by the three-month less one-month bill gap falls beats bills after fees.
- **Rule:** Buy that side of the next meeting's threshold nearest 50c at 15c to 85c, with 5% of the bankroll, and hold it to its payout.
- **Result:** Sharpe +0.77 and +6.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 7.0%; rejected.

## The claim

From 42 to 25 days before an FOMC decision, the gap between the three-month and the one-month Treasury yield gives the change of the policy rate that bills price for that one meeting. Take the Kalshi threshold of the meeting whose last price is nearest 50c. The side of it on which the implied rate falls earns more than bills after Kalshi's fee.

## The mechanism

- **What failed in `kalshi-fed-doubt-bill-path`.** It held 15 positions, under its floor of 40. Its write-up gives the cause: at 28 of 43 meetings, no threshold traded inside the band in the last 14 days, because the decision was already priced. No signal can fix that inside that window.
- **What this revision changes: the window.** Further from the meeting, more decisions are open. The report counts 34 markets priced from 10c to 90c at 30 days before the close, against 9 at 1 day (section 4).
- **Why the signal must change with it.** A one-month bill doesn't reach a meeting more than 30 days away. A three-month bill does. So the gap between the two yields holds most of a move at that meeting.
- **The meeting after it is in the gap too.** Scheduled meetings are about 42 days or more apart. With `L` days to the first, a move there has the share `(90 − L)/90`, less `(30 − L)/30` when `L` is under 30. A move at the second has at most `(48 − L)/90`. Above 24 days, the second share is less than half of the first. So a move of 0.25 priced for the second meeting alone adds less than 0.125 to the implied rate, and can't change the side by itself. That sets the window's end at 25 days.
- **A same-day gap, with no anchor.** The parent read a change since the last statement, so any drift in the supply of bills since then was in its signal. Here both yields are of the same day, and a shift common to both cancels.
- **Who loses:** Kalshi traders who price a decision a month away from headlines, before the blackout and the last data make it clear, while the bill market has moved.
- **Why it may fail:** Diercks, Katz and Wright (2026) find Kalshi's Fed prices at least as good as fed funds futures, which price a meeting better than bills do. The gap also holds a term premium and month-end effects. The rule multiplies it by 1.5 at 30 days and by 1.9 at 42 days. So an error of 7 basis points becomes 10 to 13, against the 12.5 that decide the side. A move of more than 0.25 priced for the second meeting can also change the side. A steady term premium would push the rule towards yes. All four earlier members were rejected.

## The sources

- **Main source:** the research report on `KALSHI-FED`, section 8, "Thresholds in doubt only" (`docs/tickers/KALSHI-FED.md`). It read the full history to `data_through: 2026-12-14`, so the spec sets `source` with `sample_end: 2026-12-14`.
- **Diercks, Katz and Wright (2026),** "Kalshi and the Rise of Macro Markets", FEDS 2026-010, dated 12 February 2026 (#1321). It argues against the claim.
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?" (`docs/literature/prediction-market-calibration.md`): prices are pulled toward 50c far from expiry. That favours a rule which takes a side there.

The conversion from the two yields to an implied change is arithmetic, not a result from a source.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, with each FRED series as known then:

- **The meeting:** the open `KALSHI-FED` markets with a threshold in their id, grouped by the UTC day on which they close. Only the next meeting counts, and only when it closes at most `days_to_close: 42` and at least `min_days: 25` days from now.
- **The rate now:** the effective funds rate is `DGS3MO` less `T3MFF`, on the last day that has both. The upper bound of the target is that rate rounded up to the next multiple of 0.25.
- **The gap:** `DGS3MO` less `DGS1MO` (the three-month and the one-month Treasury yields), on the last day that has both.
- **The priced change:** the gap divided by the share of the meeting's move that is in it. With `L` days to the close, `quarter: 90` and `month: 30`, the share is `(90 − L)/90 − max(0, 30 − L)/30`. The rule ignores the second meeting.
- **The implied rate:** the upper bound now plus the priced change.
- **The threshold in doubt:** the meeting's market whose last trade is nearest 50c in whole cents. The market id breaks a tie.
- **The side:** yes when the implied rate is 0.125 or more above the threshold, else no, as in the parent.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

All parameters were chosen before the test and are not searched. The window comes from the days between meetings and the spans of the two bills. The band, the stake, the side and the choice of the threshold are the parent's.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains from several meetings in more than one year, and more positions than the parent's 15.

Refuted by a mean excess over bills at or below 0, by fewer than 40 settled positions (the report's floor), or by a `rejected` verdict. One meeting can give more than one position, when the threshold in doubt moves. There are only about 43 meetings, so the rule may still miss the floor.

## The test

`uv run python scripts/backtest.py kalshi-fed-doubt-bill-forward` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and `FED`), from 4 July 2021 to 27 December 2026 (2,003 daily periods). It read each FRED series as known at each decision. It is one trial, the fifth of the family. No parameter changed after the run. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_doubt_bill_forward.py`, and its tests are in `tests/test_kalshi_fed_doubt_bill_forward.py`.

The four earlier members were rerun as of their own records' times. They now count 5 trials, and all four stay `rejected`.

## The result

**Rejected.** The bankroll earned +6.0% a year (+37.9% in total) against bills' +3.7% a year (+22.3%), with 3.6% volatility (`backtests/kalshi-fed-doubt-bill-forward.json`). Its Sharpe ratio was +0.77, its Sortino ratio +0.98 and its drawdown 7.0%. These returns are net of costs and before UK tax. The deflated Sharpe ratio is 0.649 against the level of 0.95, over 5 trials, and StepM doesn't reject. The monthly Sharpe gap over bills, after UK tax, is +0.171, with a one-sided p of 0.16 over 66 months.

**The thesis is refuted by its own test.** Two of its three tests failed. The verdict is `rejected`, and 32 positions settled, under the floor of 40. The third passed: the mean excess over bills is above 0. The rule has the highest Sharpe ratio of the five members, but the sample can't tell it from luck.

**The window did what it was changed to do.** The rule filled 33 positions, against the parent's 15. It held a position at 30 of the 43 meetings that closed. Of 414 orders in 37 markets, 33 filled.

| Closed in | Settled positions | Won | Net after fees |
|---|---|---|---|
| 2022 | 7 | 6 | +$3,967 |
| 2023 | 6 | 4 | +$8,798 |
| 2024 | 6 | 4 | −$5,230 |
| 2025 | 7 | 5 | +$4,383 |
| 2026 | 6 | 4 | +$1,852 |

The 32 settled positions gained $13,770 after fees, and 23 of them won. The rule staked $67,389 and paid $1,194 of fees on all 33. One position, on January 2027, is open.

- **Two meetings decide the size of the result.** May 2023, above 5.00%, gave +$6,281, which is 46% of the net gain. September 2024, above 5.00%, lost $5,877: bills implied a cut of 25 basis points, and the Fed cut by 50. The parent lost on the same threshold.
- **The bills added little where they disagreed with Kalshi.** This split was made after the test, so it is a description and not evidence. At 23 of the 32 positions, the rule bought the side that cost more than 50c. 21 of those won, against about 18 that their prices implied. At the other 9, the bills opposed Kalshi's favourite. 2 of those won, against about 3 that their prices implied, and May 2023 was one of the two. So most of the wins were favourites, as in the `kalshi-fed-far-favourites` family. A signal with news in it should win where it disagrees with the price.
- **The fills are uneven.** 8 of the 33 positions cost less than $150 each, against a stake of about $5,000. So the bankroll's return rests on about 20 positions.

**After the source.** The report's `data_through` is 14 December 2026, so 13 periods are after it, under the 36 needed to judge.

## What it had to do without

- **A price of one meeting.** The three-month yield also spans the meeting after. FRED has no two-month yield. The Treasury's own daily par yield curve is the source to add for it, and is under `wanted`. Fed funds futures (`ZQ`) price each meeting itself, and are there too.
- **More meetings.** 43 meetings closed in the sample. A rule with about one position a meeting needs more years to reach the floor of 40.
- **No order book.** An order fills only at later taker trades on its side, so the fills say nothing about the spread.

## Literature

Each source that the thesis cites is covered: the research report is `docs/tickers/KALSHI-FED.md`, Diercks, Katz and Wright (2026) is #1321, and Page and Clemen (2013) is `docs/literature/prediction-market-calibration.md`. No new literature issue was opened.
