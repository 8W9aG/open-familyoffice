# Buy the side of the Fed threshold in doubt that the rate implied by one-month bills favours

Draw `draw-1223232338` (revise, prediction markets, daily, revising `kalshi-fed-doubt-bill-lead`). This unit is a new trial in the `kalshi-fed-bill-lead` family, so its spec names `family: kalshi-fed-bill-lead`. The choice of the threshold in doubt comes from section 8 of the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), so this revision carries hindsight too. This thesis was committed before any code was written or any backtest was run.

## The claim

In the last 14 days before an FOMC decision, the one-month Treasury yield gives the policy rate that the bill market expects after that one meeting. Take the Kalshi threshold of the meeting whose last price is nearest 50c. The side of it on which the implied rate falls earns more than bills after Kalshi's fee.

## The mechanism

- **What failed in `kalshi-fed-doubt-bill-lead`.** Its write-up gives two causes. The rule needed a 0.15-point move of the 3-month bill in 28 days, so it held only 4 positions in five years. And a 3-month bill prices the mean rate over three months, not one meeting.
- **A third fault, in both earlier members.** Their signal gives a direction, up or down, and never reads where the threshold is. A cut can be certain while the doubt is about a second cut. The direction then says no at every threshold, whatever the size of the cut that bills price. `kalshi-fed-doubt-bill-spread` fixed the few positions (22), but it kept this fault, and it lost.
- **What this revision changes.** It compares a level with a level. A one-month bill bought within 14 days of a meeting spans that meeting and no other. The day after the last statement, the same yield spanned no meeting. So the change between the two days is the priced change of the policy rate, times the share of the month that comes after the meeting. The yield's usual gap to the funds rate is in both days, so it cancels.
- **It takes a side at every meeting.** The implied rate is always on one side of the threshold. So the rule needs no large move, and the number of meetings is its only limit.
- **Who loses:** Kalshi traders who price the size of the decision from headlines, while the bill market has moved.
- **Why it may fail:** Diercks, Katz and Wright (2026) find Kalshi's Fed prices at least as good as fed funds futures, which price a meeting better than bills do. One-month bills also move with the supply of bills, the debt ceiling and month ends. At 14 days before the meeting, an error of 5 basis points in the yield is an error of about 9 in the implied rate, against the 12.5 that separate two outcomes. All three earlier members were rejected.

## The sources

- **Main source:** the research report on `KALSHI-FED`, section 8, "Thresholds in doubt only" (`docs/tickers/KALSHI-FED.md`). It read the full history to `data_through: 2026-12-14`, so the spec sets `source` with `sample_end: 2026-12-14`.
- **Diercks, Katz and Wright (2026),** "Kalshi and the Rise of Macro Markets", FEDS 2026-010, dated 12 February 2026 (#1321). It argues against the claim.
- **Page and Clemen (2013),** "Do prediction markets produce well-calibrated probability forecasts?" (`docs/literature/prediction-market-calibration.md`): prices are pulled toward 50c far from expiry, and less so near it.

The conversion from the yield to an implied rate is arithmetic, not a result from a source.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the thesis uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, with each FRED series as known then:

- **The last statement:** the last scheduled FOMC statement at or before the decision.
- **The rate now:** the effective funds rate is `DGS3MO` less `T3MFF`, on the last day that has both. The upper bound of the target is that rate rounded up to the next multiple of 0.25.
- **The priced change:** the last value of `DGS1MO` (the one-month Treasury yield), less its value on the first day after the statement's UTC day. For each meeting, divide this by the share of the month after the meeting: (`month: 30` − days to the close) / 30.
- **The implied rate:** the upper bound now plus the priced change.
- **The meetings:** the open `KALSHI-FED` markets with a threshold in their id that close within `days_to_close: 14` days. A meeting is the markets that close on one UTC day.
- **The threshold in doubt:** for each meeting, the market whose last trade is nearest 50c in whole cents. The market id breaks a tie.
- **The side:** a market pays yes when the upper bound is above its threshold. The lowest outcome that pays is 0.25 above it. So the side is yes when the implied rate is 0.125 or more above the threshold, which is nearer to that outcome than to the threshold. Else it is no.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

All parameters were chosen before the test and are not searched. The 14-day window leaves at least half of the month after the meeting. The band, the stake and the choice of the threshold are those of `kalshi-fed-doubt-bill-lead`.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains from several meetings in more than one year, and more positions than the 22 of `kalshi-fed-doubt-bill-spread`.

Refuted by a mean excess over bills at or below 0, by fewer than 40 settled positions (the report's floor), or by a `rejected` verdict. There were about 45 meetings from 2021 to 2026, and at some of them no threshold trades inside the band. So the rule may miss the floor of 40 even if the edge is real.
