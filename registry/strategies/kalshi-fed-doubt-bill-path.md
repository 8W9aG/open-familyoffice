# Buy the side of the Fed threshold in doubt that the rate implied by one-month bills favours

Draw `draw-1223232338` (revise, prediction markets, daily, revising `kalshi-fed-doubt-bill-lead`). This unit is a new trial in the `kalshi-fed-bill-lead` family, so its spec names `family: kalshi-fed-bill-lead`. The choice of the threshold in doubt comes from section 8 of the research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), so this revision carries hindsight too. This thesis was committed before any code was written or any backtest was run.

## In brief

- **Claim:** In a Fed meeting's last 14 days, the side of the threshold in doubt on which the rate implied by one-month bills falls beats bills after fees.
- **Rule:** Buy that side of each meeting's threshold nearest 50c at 15c to 85c, with 5% of the bankroll, and hold it to its payout.
- **Result:** Sharpe +0.25 and +4.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 7.1%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-fed-doubt-bill-path --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and `FED`), from 4 July 2021 to 23 December 2026 (1,999 daily periods). It read each FRED series as known at each decision. It is one trial. No parameter changed after the first run. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_doubt_bill_path.py`, and its tests are in `tests/test_kalshi_fed_doubt_bill_path.py`.

This PR also registers `DGS1MO` as a ticker. The run reran the three earlier members of the family, whose records now count 4 trials. All three stay `rejected`.

## The result

**Rejected.** The bankroll earned +4.6% a year (+28.0% in total) against bills' +3.7% a year (+22.3%), with 4.1% volatility (`backtests/kalshi-fed-doubt-bill-path.json`). Its Sharpe ratio was +0.25, its Sortino ratio +0.35 and its drawdown 7.1%. The deflated Sharpe ratio is 0.373 against the level of 0.95, over 4 trials, and StepM doesn't reject. The monthly Sharpe gap over bills is +0.029, with a one-sided p of 0.40 over 66 months.

**The thesis is refuted by its own test.** The verdict is `rejected`, and the rule held 15 positions, under the floor of 40 and under the 22 of `kalshi-fed-doubt-bill-spread`. I expected more than 22. The mean excess over bills is above 0, but only by 0.0013% a day, which is noise. The rule sent orders for 17 markets, and 15 filled.

| First fill | Threshold in doubt | Side | Mean cost with fee | Net |
|---|---|---|---|---|
| 12 June 2022 | June 2022, above 1.50% | yes | 18c | +$1,270 |
| 14 July 2022 | July 2022, above 2.50% | no | 38c | +$8,533 |
| 8 September 2022 | September 2022, above 3.00% | no | 29c | −$1,290 |
| 14 September 2022 | September 2022, above 3.25% | no | 85c | +$1,014 |
| 9 March 2023 | March 2023, above 5.00% | no | 47c | +$3,534 |
| 14 March 2023 | March 2023, above 4.75% | yes | 76c | +$1,813 |
| 1 June 2023 | June 2023, above 5.25% | no | 74c | +$805 |
| 5 September 2024 | September 2024, above 5.00% | yes | 65c | −$6,591 |
| 29 October 2024 | November 2024, above 4.75% | yes | 15c | −$5 |
| 5 December 2024 | December 2024, above 4.50% | yes | 30c | −$629 |
| 9 September 2025 | September 2025, above 4.00% | yes | 84c | +$1,220 |
| 28 November 2025 | December 2025, above 3.75% | yes | 16c | −$89 |
| 22 July 2026 | July 2026, above 3.75% | no | 83c | +$870 |
| 3 September 2026 | September 2026, above 3.75% | no | 55c | −$6,895 |
| 15 October 2026 | October 2026, above 4.00% | yes | 28c | −$203 |

The positions gained $3,357 after fees, on $48,576 staked, with $1,170 of fees. 8 of the 15 won.

- **The gain came early.** 2022 gave +$9,527 and 2023 +$6,152. From 2024 to 2026 the rule lost $12,321, with 2 wins in 8. One position, July 2022, is more than all of the net gain.
- **Reading the level changed the side.** In March 2023 and September 2025 `kalshi-fed-doubt-bill-lead` bought no after a fall in bills, and lost. This rule bought yes at the same thresholds and won, because the implied rate stayed above them. In September 2024 the earlier rule won its largest bet on a cut of 50 basis points. This rule lost on it, because one-month bills priced nearer to 25. Three meetings can't say which reading is better.
- **It was wrong at the two large surprises.** In September 2024 and September 2026, the threshold in doubt was close to 50c and bills implied the smaller move. The Fed made the larger one both times. The two bets lost $13,486 together.

**Why so few positions.** Taking a side at every meeting was not enough. 43 meetings closed in the sample. At 28 of them, the threshold nearest 50c never traded from 15c to 85c at a decision in the last 14 days. The rule sent orders at the other 15. So the limit is the number of meetings in real doubt, about 3 a year. No signal can fix that inside this window.

**After the source.** The report's `data_through` is 14 December 2026, so 9 periods are after it, under the 36 needed to judge.

## What it had to do without

- **A clean price of one meeting.** The one-month yield also moves with the supply of bills and with month ends. Fed funds futures (`ZQ`) price the meeting itself, and are under `wanted`.
- **More meetings in doubt.** Fifteen positions in five years can't show or rule out an edge of a normal size. A further revision of this family on Kalshi's Fed markets has the same limit.
- **No order book.** An order fills only at later taker trades on its side, so the fills say nothing about the spread. Five positions filled less than $700 each, a small part of the 5% stake.

## Literature

Each source that the thesis cites is covered: the research report is `docs/tickers/KALSHI-FED.md`, Diercks, Katz and Wright (2026) is #1321, and Page and Clemen (2013) is `docs/literature/prediction-market-calibration.md`. No new literature issue was opened.
