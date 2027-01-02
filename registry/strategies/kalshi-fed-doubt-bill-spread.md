# Buy the side of the Fed threshold in doubt that the bill-to-fed-funds spread favours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1222032625` (revise, prediction markets, daily, revising `kalshi-fed-doubt-bill-lead`). This unit is a new trial in the `kalshi-fed-bill-lead` family, so its spec names `family: kalshi-fed-bill-lead`. Because `kalshi-fed-doubt-bill-lead` took its idea from section 8 of the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), this revision also carries hindsight and counts as a trial in that family. This thesis was committed before any code was written or any backtest was run.

## In brief

- **Claim:** Within 30 days of an FOMC meeting, the threshold in doubt favoured by `T3MFF` beats bills after fees.
- **Rule:** When `T3MFF` is at least 0.125 points from zero, buy that side of the threshold nearest 50c at 15c to 85c, staking 5%.
- **Result:** Sharpe −0.52 and +2.0% a year, against bills' +3.7% a year, from 2021 to 2026, with an 8.7% drawdown; rejected.

## The claim

Within 30 days before an FOMC decision, take the one Kalshi Fed threshold of each meeting whose last trade is nearest 50c. The side that FRED's 3-month Treasury yield minus the federal funds rate (`T3MFF`) favours earns more than bills after Kalshi's fee. A spread of +0.125 percentage points or more favours yes ("the upper bound is above the threshold"). A spread of −0.125 percentage points or less favours no.

## The mechanism

- **Why `kalshi-fed-doubt-bill-lead` failed.** That rule held only 4 positions in five years, far below its 40-position floor. It required a 28-day move of 0.15 percentage points in `DTB3` during the final 7 days of a meeting. Most meetings do not follow a sharp 28-day bill move, and by the final week most decisions are already priced.
- **The spread level reads the priced move directly.** Under the expectations hypothesis, `T3MFF` (3-month Treasury yield minus the effective federal funds rate) measures the policy rate change priced over the next three months. A 28-day change in `DTB3` fades to zero once bills finish repricing. By contrast, `T3MFF` stays above +0.125 points whenever the bill market prices at least half a hike. It stays below −0.125 points whenever the bill market prices at least half a cut.
- **Thirty days catches the inter-meeting contest.** Section 4 of `docs/tickers/KALSHI-FED.md` finds 34 settled markets between 10c and 90c at 30 days before the decision, against 9 a day before. Widening the window from 7 days to 30 days enters while the threshold in doubt is still contested. Staying within 30 days avoids the thin 30-to-100-day window where 1,227 of `kalshi-fed-bill-lead`'s 1,292 orders failed to fill.
- **Who loses:** Kalshi traders who leave quotes stale relative to the Treasury bill curve, and takers who trade against the bill-implied path.
- **Why it may fail:** Diercks, Katz and Wright (2026) find Kalshi's Fed prices at least as accurate as fed funds futures. `T3MFF` prices the average rate over three months, not one meeting, and carries a term and liquidity spread. On a hold meeting when later meetings price a move, `T3MFF` can point the wrong way for the near meeting's threshold in doubt. Both earlier family members (`kalshi-fed-bill-lead` and `kalshi-fed-doubt-bill-lead`) were rejected.

## The sources

- **Main source:** the research report on `KALSHI-FED`, sections 4 and 8, "Thresholds in doubt only" (`docs/tickers/KALSHI-FED.md`). It read the full history to `data_through: 2026-12-14`, so the spec sets `source` with `sample_end: 2026-12-14`.
- **Karnaukh (2018),** "The Dollar Ahead of FOMC Target Rate Changes", Dice Center Working Paper 2018-14, Ohio State University, dated 26 July 2018. Its sample runs from January 1994 to December 2015 (#2325). Its 0.125-point cutoff (half a 25-basis-point step) separates expected FOMC moves from holds, and `fomc-dollar-expected-move` uses `T3MFF` at that cutoff.
- **Diercks, Katz and Wright (2026),** "Kalshi and the Rise of Macro Markets", FEDS 2026-010, dated 12 February 2026 (covered by #1321). It argues against the claim.
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?" (`docs/literature/prediction-market-calibration.md`): far from expiry, fewer traders correct a price.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So this thesis uses no graph edge, and it neither agrees nor disagrees with one. `T3MFF` is read as a rate-expectation signal, not through a graph edge.

## The exact rule

At 00:00 UTC each day:

- **The signal:** the last value of FRED's `T3MFF` known at the decision, in percentage points. Yes when `T3MFF` is `spread: 0.125` or more, and no when it is −0.125 or less. Else buy nothing.
- **The meetings:** the open `KALSHI-FED` markets with a threshold in their id that close within `days_to_close: 30` days. A meeting is the markets that close on one UTC day.
- **The threshold in doubt:** for each meeting, the market whose last trade is nearest 50c in whole cents. The market id breaks a tie.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. A later day can pick another threshold of the same meeting when its price moves nearer 50c.
- **Benchmark:** cash, as three-month Treasury bills.

All parameters were chosen before the test and are not searched. The `spread: 0.125` cutoff is half of one 25-basis-point FOMC step (Karnaukh 2018). The 30-day window matches the 30-day calibration horizon in section 4 of `docs/tickers/KALSHI-FED.md`. The price band (`low`, `high`) and `stake` are unchanged from `kalshi-fed-doubt-bill-lead`.

## The result expected, and what refutes it

Expected, if the claim holds: many more filled positions than the 4 of `kalshi-fed-doubt-bill-lead`, and a return above bills after fees from gains across multiple meetings.

Refuted by a mean excess over bills at or below 0, by fewer than 40 settled positions, or by a `rejected` verdict. Kalshi had about 45 meetings from 2021 to 2026, and some are holds with `T3MFF` near zero. So the rule may still fall short of 40 positions if only one threshold per meeting fills.

## The test

`uv run python scripts/backtest.py kalshi-fed-doubt-bill-spread --family` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and `FED`), from 4 July 2021 to 22 December 2026 (1,998 daily periods). It read FRED's `T3MFF` as known at each decision. It also reran `kalshi-fed-bill-lead` and `kalshi-fed-doubt-bill-lead`, so both earlier records now count 3 trials. Neither earlier verdict changed: both stay `rejected`. The rule is in `open_familyoffice/strategies/kalshi/fed/kalshi_fed_doubt_bill_spread.py`, and its tests are in `tests/test_kalshi_fed_doubt_bill_spread.py`. It is one trial.

## The result

**Rejected.** The bankroll earned +2.0% a year (+11.4% total) against bills' +3.7% a year (+22.2% total), with 3.5% volatility (`backtests/kalshi-fed-doubt-bill-spread.json`). Its Sharpe ratio was −0.53, its Sortino ratio −0.63, and its maximum drawdown 8.7%. The deflated Sharpe ratio is 0.023 against the 0.95 level over 3 trials, and StepM does not reject zero alpha. Its monthly Sharpe gap against bills is −0.1089 (one-sided p = 0.8332 over 66 months), and its daily mean excess is −0.0045%.

The revision expanded activity from 4 filled positions in `kalshi-fed-doubt-bill-lead` to 22 filled positions out of 289 orders. Fees took 1.20% of starting capital, with 0.45% mean gross exposure and 23.9% time in market (489 days). That still falls below the 40-position floor, and the thesis is refuted on returns too. The rule was active in 27 months (15 positive, 12 negative). Yearly daily excess summed to 0.00 percentage points in 2021, −7.01 in 2022, and −1.45 in 2023. It summed to +1.38 in 2024, −0.87 in 2025, and −0.96 in 2026. The worst daily drops came in 2022 (2022-07-15 at −3.00% and 2022-09-23 at −2.45%) and on 2023-06-01 (−2.87%). Even during the active hiking and cutting cycles, `T3MFF` did not beat Kalshi's threshold-in-doubt prices after fees.

**After the source.** Only 8 periods fall after the `KALSHI-FED` report's `data_through` of 14 December 2026, under the 36 needed to judge.

## What it had to do without

- **No order book.** Only 22 of 289 orders filled at later taker trades on the same side, and fills reflect stale trade prices without bid-ask spreads.
- **A three-month spread as a proxy for one meeting.** `T3MFF` averages expectations over three months, so later meetings can push it past ±0.125 points even when the near meeting is a hold. CME 30-day fed funds futures (`ZQ`) would price each meeting directly and are listed under `wanted`.
- **Short history.** Five and a half years of Kalshi Fed markets hold too few contested meetings to reach 40 settled positions on one threshold per meeting.

## Literature

Every source cited by this thesis is already covered. The `KALSHI-FED` research report is `docs/tickers/KALSHI-FED.md`, and Page and Clemen (2013) is `docs/literature/prediction-market-calibration.md`. Karnaukh (2018) is covered by #2325, and Diercks, Katz and Wright (2026) is covered by #1321. No new literature issue was opened.
