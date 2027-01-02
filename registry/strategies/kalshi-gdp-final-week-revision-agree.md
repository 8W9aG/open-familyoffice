# Follow the last week's GDPNow revision in Kalshi's GDP markets only where the nowcast is past the threshold

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1214085602`: a revise draw for a weekly strategy in the prediction markets market. It names `kalshi-gdp-final-week-revision`. This unit is a new trial in that unit's family (`family: kalshi-gdp-final-week-revision`), not a replacement: the earlier unit's result stays published. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag the past week's GDPNow revision in the final week, at thresholds that the nowcast has passed.
- **Rule:** In each GDP market's last week, after GDPNow moves 0.3 points, buy that side at 15c to 85c if the nowcast is 0.5 points past the threshold.
- **Result:** Sharpe +0.57 and +8.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.4% and 0.05% exposure; rejected.

## What failed in the earlier unit

`kalshi-gdp-final-week-revision` bought the side of each GDP market that the past week's GDPNow revision favoured, in the market's last 7 days. The harness rejected it, with Sharpe +0.36, a deflated Sharpe ratio of 0.863 and a mean gross exposure of 0.03%. Its write-up found two faults:

- **The largest losses were on the far side of the print.** A revision moves every threshold the same way, so the rule bought yes after a rise even where the nowcast was still below the threshold. In the second quarter of 2025 it bought yes at 3.0% at 28c and lost $6,476. In the fourth quarter of 2024 it bought no at 2.0% and lost $4,144 when the print was 2.3%. The eight quarters other than the first quarters of 2022 and 2025 lost $5,442 together.
- **Order counts.** The replay recorded 30 fills from 113 requests. The other 83 requests could include skipped repeats. An unfilled order was made again the next day only while the revision still held.

## The claim

In the last seven days before the BEA's advance estimate, a GDPNow revision of 0.3 points or more over the past seven days is not yet fully in the prices of Kalshi's GDP markets, at the thresholds that the nowcast has already passed. So after a rise, yes is underpriced on each market whose threshold is at least 0.5 points below the latest nowcast. After a fall, no is underpriced on each market whose threshold is at least 0.5 points above it. Buying that side at 15c to 85c as a taker, and holding it to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The revision is news, and the level says where the news lands.** GDPNow's last revisions take in the data that the BEA itself uses, and its error is smallest just before the release (Higgins, 2014). A revision tells the direction of the news. The level tells which thresholds the news has carried the nowcast past. A market whose threshold is near the nowcast is close to a coin flip whatever the revision, so the rule doesn't trade it.
- **A thin market underreacts.** Ottaviani and Sørensen (2015) show that the price of a binary market underreacts to news when traders have different beliefs and each can stake only a bounded amount. Wolfers and Zitzewitz (2004) find that a prediction market follows news with a lag behind deeper markets (`docs/literature/prediction-markets-survey.md`).
- **Who loses:** the makers whose resting quotes are not updated after a revision, and the traders who hold on to the nowcast of a week earlier or to the last print.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read only the level, with a margin of 1.0 point, over the last 90 days. It lost where the market disagreed with a nowcast that had not moved. `kalshi-gdp-final-week-revision` read only the revision. This unit needs both: a fresh revision, and a nowcast already past the threshold on the revision's side.

## The sources

- **Main source:** Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. **Published:** 2015. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- Higgins, P. (2014), "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7.
- Wolfers, J. and Zitzewitz, E. (2004), "Prediction Markets", *Journal of Economic Perspectives* 18(2), 107–126, reviewed in `docs/literature/prediction-markets-survey.md`.
- The write-ups of `kalshi-gdp-final-week-revision` and `kalshi-gdp-nowcast`.

**Hindsight:** the margin filter comes from the earlier unit's losses, which this unit's backtest spans again. So the span is not out of sample for the filter. The family counts this unit as its second trial, and the deflated Sharpe ratio counts both.

## What the dependency graph says

`registry/graphs/all.json` has `fred/GDPNOW` as a member, but `KALSHI-GDP` is not a member, so no edge goes into or out of it. There is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- Series: Kalshi's GDP markets (`KXGDP`, with the earlier `GDP`). The market's id names its threshold T, such as `KXGDP-25JUL30-T3.5`. Yes pays when the advance estimate of the quarter before the market's close is above T. The threshold and the quarter are read as in `kalshi-gdp-nowcast`.
- Signal: FRED's `GDPNOW`, with each ALFRED vintage known from the day after its release, as the store gives it.
- Decision: once a day at 00:00 UTC, for each open market with a trade that closes within `days_to_close` = 7 days. Each market is bought at most once.
- Revision: n is the latest nowcast of the market's quarter known at the decision, and n0 is the latest one that the rule noted at or before `lookback` = 7 days earlier. A market with no n0 is skipped. If n − n0 ≥ `revision` = 0.3 points, the side is yes. If n0 − n ≥ 0.3, the side is no. Else buy nothing. This is the earlier unit's rule, unchanged.
- Agreement, new: buy yes only if n − T ≥ `margin` = 0.5 points. Buy no only if T − n ≥ 0.5 points.
- Band: buy the side when its last traded price is from `low` = 15c to `high` = 85c.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision.
- Fill, changed: as a taker, at the prices of later trades in which a taker bought the same side, up to each trade's size. The part of the order that is not filled stays on the book until the market closes or the advance estimate is released, whichever is first. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its payout.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The margin of 0.5 points is half of `kalshi-gdp-nowcast`'s 1.0 point, because the nowcast's error is smaller in the last week. It and the other values are set here, before any test. No other value will be tried.

## The result expected, and what refutes it

Expected: fewer positions than the earlier unit's 30 fills, a larger share of them won, and a mean excess return over bills above 0 with a smaller drawdown than its 3.4%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The agreement filter is refuted if the sides bought win no more often than their mean price with the fee, or if it gains less on each dollar staked than the earlier unit's +17.6%.

## The test

`scripts/backtest.py kalshi-gdp-final-week-revision-agree --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `GDP` and `KXGDP` markets, from 2 July 2021 to 14 December 2026 (1,992 days). The rule is `open_familyoffice/strategies/kalshi/kalshi_gdp_final_week_revision_agree.py`, with its tests in `tests/test_kalshi_gdp_final_week_revision_agree.py`. It ran with the parameters above and with no others. The family now has 2 trials, and the run also reran `kalshi-gdp-final-week-revision`, whose record now counts 2 trials. Its verdict stays rejected.

## The result

**Rejected.** The bankroll earned +8.1% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.57 and its drawdown 1.4% (`backtests/kalshi-gdp-final-week-revision-agree.json`). StepM rejects a mean excess of zero at a family-wise error of 10%, which the earlier unit did not do. Two checks reject the rule:

- The deflated Sharpe ratio is 0.887 against the level of 0.95, over 2 trials.
- The mean gross exposure is 0.05%, under the harness's least of 1%. 16 of its 47 orders filled at later taker trades.

Fees were 1.30% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: the mean excess is +0.012% a day, three times the earlier unit's +0.004%.

**The thesis did not hold.** The mean excess return is above 0, but the harness rejects the rule, and the thesis made that a refutation. The agreement filter itself is not refuted. A separate replay of the same run, used only for this write-up, lists each position. 13 of the 16 positions won, 81%. By the contract, 85% of the contracts bought paid out, at a mean cost of 54.2c a contract with the fee. By the dollar, they cost $48,492 and gained $27,636, +57.0% on each dollar, against the earlier unit's +17.6%.

| Quarter | Release | Side | Positions | Won | Gain |
| --- | --- | --- | --- | --- | --- |
| 2021 Q4 | January 2022 | no | 1 | 0 | −$1,202 |
| 2022 Q1 | April 2022 | no | 3 | 3 | +$6,669 |
| 2022 Q2 | July 2022 | no | 1 | 1 | +$3,039 |
| 2023 Q1 | April 2023 | yes | 2 | 1 | −$569 |
| 2024 Q2 | July 2024 | yes | 3 | 3 | +$344 |
| 2024 Q4 | January 2025 | no | 1 | 1 | +$548 |
| 2025 Q1 | April 2025 | no | 5 | 4 | +$18,810 |

- **The filter removed the losses that it was made for.** The earlier unit's yes at 3.0% in the second quarter of 2025 and no at 2.0% in the fourth quarter of 2024 are gone. Those losses were in the sample that this filter was chosen from, so this is not evidence out of sample.
- **Two quarters still make most of the profit.** The first quarters of 2022 and of 2025 gained $25,479 of the $27,636. The other five quarters gained $2,157 together. Seven quarters, with two large ones, are too few to tell a lag from luck.
- **A fill can come late.** The no at −1.5% in the first quarter of 2025 filled on the day of the release, at 27c, and lost $2,613 when the print was −0.3%. The order rested from its decision, and the band was read only at the decision.
- **Resting orders filled few more.** 16 of 47 orders filled, 34%, against the earlier unit's 30 of 113, 27%. The markets have few taker trades on the side that the rule buys.

## What it had to do without

- **The order book.** The replay fills only at later taker trades on the same side. The replay recorded 16 fills from 47 requests. The other 31 requests could include skipped repeats. With quotes, more orders would fill, and the exposure might pass the harness's least. At 5% a market for a week a quarter, the exposure would still be near the least of 1% even if every order filled.
- **GDPNow's own daily path.** The rule reads the nowcast from ALFRED's vintages, each known from the day after its release.
- **More quarters.** Kalshi's GDP markets start in 2021, so the run has only about 20 releases, of which 7 gave a trade.

## Literature

The thesis cites Ottaviani and Sørensen (2015), which #1682 already covers, and Higgins (2014), which #1769 already covers. Wolfers and Zitzewitz (2004) has a page in `docs/literature/prediction-markets-survey.md`. So this unit opened no literature issue.
