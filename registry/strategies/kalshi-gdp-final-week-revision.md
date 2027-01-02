# Follow the last week's GDPNow revision in Kalshi's GDP markets in their final week

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1210123039`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series already have three weekly units, and the CPI markets have five rules that read CPI news. No weekly unit trades `KALSHI-GDP`, a suggested ticker. So this unit trades it, in the last week before each advance GDP release. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag the past week's GDPNow revision in the week before the advance estimate.
- **Rule:** In each GDP market's last week, after GDPNow moves 0.3 points in a week, buy that side at 15c to 85c with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.36 and +5.3% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.4% and 0.03% exposure; rejected.

## The claim

In the last seven days before the BEA's advance estimate of a quarter's real GDP growth, a change of 0.3 points or more in the Atlanta Fed's GDPNow nowcast of that quarter over the past seven days is not yet fully in the prices of Kalshi's GDP markets. So after GDPNow rose, yes on each market of that quarter is underpriced, and after it fell, no is underpriced. Buying that side at 15c to 85c as a taker, and holding it to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The final revisions are the best information.** GDPNow sums the monthly data that the BEA itself uses. The data of the last weeks before the release, such as the advance report on goods trade and inventories, enter the BEA's estimate almost one for one, and GDPNow's error is smallest just before the release (Higgins, 2014). A revision in that week is new information about the number that the market settles on.
- **A thin market underreacts.** Ottaviani and Sørensen (2015) show that the price of a binary market underreacts to news when traders have different beliefs and each can stake only a bounded amount. Wolfers and Zitzewitz (2004) find that a prediction market follows news with a lag behind deeper markets (`docs/literature/prediction-markets-survey.md`). The 3,138 requests from `kalshi-gdp-nowcast` include repeats, so they cannot establish market depth.
- **Who loses:** the makers whose resting quotes are not updated after a revision, and the traders who hold on to the nowcast of a week earlier or to the last print.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read the level of GDPNow against the threshold, over the last 90 days, and lost where the market disagreed with the nowcast. This unit reads only the change in GDPNow over a week, only in the final week, and doesn't ask how far the nowcast is from the threshold. A revision is news that the price can lag. A level is a forecast that the market can rightly doubt. `kalshi-cpi-nowcast-momentum` and `kalshi-cpi-nowcast-gap` read the Cleveland Fed's nowcast in the CPI markets, and needed a 15c move in the price first. This rule needs no move in the price.

## The sources

- **Main source:** Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. **Published:** 2015. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- Higgins, P. (2014), "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7. This is the nowcast's model, as in `kalshi-gdp-nowcast`.
- Wolfers, J. and Zitzewitz, E. (2004), "Prediction Markets", *Journal of Economic Perspectives* 18(2), 107–126, reviewed in `docs/literature/prediction-markets-survey.md`.
- The write-up of `kalshi-gdp-nowcast`: the markets, the fills and the nowcast's misses.

## What the dependency graph says

`registry/graphs/all.json` (built 2026-12-08) has `fred/GDPNOW` as a member, but `KALSHI-GDP` is not a member, so no edge goes into or out of it. There is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- Series: Kalshi's GDP markets (`KXGDP`, with the earlier `GDP`). The market's id names its threshold T, such as `KXGDP-25JUL30-T3.5`. Yes pays when the advance estimate of the quarter before the market's close is above T. The threshold and the quarter are read as in `kalshi-gdp-nowcast`.
- Signal: FRED's `GDPNOW`, with each ALFRED vintage known from the day after its release, as the store gives it.
- Decision: once a day at 00:00 UTC. At each decision the rule notes the latest nowcast known of each quarter. It reads each open market with a trade that closes within `days_to_close` = 7 days. Each market is bought at most once.
- Revision: n is the latest nowcast of the market's quarter known at the decision, and n0 is the latest one that the rule noted at or before `lookback` = 7 days earlier. A market with no n0 is skipped. If n − n0 ≥ `revision` = 0.3 points, the side is yes. If n0 − n ≥ 0.3, the side is no. Else buy nothing.
- Band: buy the side when its last traded price is from `low` = 15c to `high` = 85c. Out of the band, the contract has little left to gain, or the market has a strong view against the revision.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision. The rule holds positions only a week a quarter, so a smaller stake would leave the mean gross exposure under the harness's least of 1%.
- Fill: as a taker, only at the prices of later trades in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its payout.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The values of 7 days, 0.3 points, 15c to 85c and 5% are set here, before any test. No other value will be tried.

## The result expected, and what refutes it

Expected: a mean excess return over bills above 0, from fewer positions than `kalshi-gdp-nowcast`'s 115, and a return on each dollar staked above that unit's +0.6%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The revision filter is refuted if the sides bought win no more often than their mean price with the fee.

## The test

`scripts/backtest.py kalshi-gdp-final-week-revision` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `GDP` and `KXGDP` markets, from 2 July 2021 to 10 December 2026 (1,988 days). The rule is `open_familyoffice/strategies/kalshi/kalshi_gdp_final_week_revision.py`, with its tests in `tests/test_kalshi_gdp_final_week_revision.py`. It ran with the parameters above and with no others, so the record counts 1 trial. The unit names no `family`: it is a new rule, not a revision of `kalshi-gdp-nowcast`, though both read GDPNow.

## The result

**Rejected.** The bankroll earned +5.3% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.36 and its drawdown 3.4% (`backtests/kalshi-gdp-final-week-revision.json`). Three checks reject it:

- The deflated Sharpe ratio is 0.863 against the level of 0.95, over 1 trial.
- StepM doesn't reject a mean excess of zero at a family-wise error of 10%.
- The mean gross exposure is 0.03%, under the harness's least of 1%. The rule holds a position only in the last days before a release, and 30 of its 113 orders filled at later taker trades.

Fees were 1.48% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: the mean excess is +0.004% a day, too small to tell from zero.

**The thesis did not hold.** The mean excess return is above 0, but the harness rejects the rule, and the thesis made that a refutation. The revision filter itself is not refuted. A separate replay of the same run, used only for this write-up, lists each position. The 30 positions settled in 10 quarters' events. 18 of them won, 60%, at a mean cost of 53.8c a contract with the fee. By the dollar, they cost $49,949 and gained $8,783, +17.6% on each dollar, against `kalshi-gdp-nowcast`'s +0.6%.

| Quarter | Release | Side | Positions | Won | Gain |
| --- | --- | --- | --- | --- | --- |
| 2021 Q4 | January 2022 | no | 2 | 0 | −$230 |
| 2022 Q1 | April 2022 | no | 4 | 4 | +$7,974 |
| 2022 Q2 | July 2022 | no | 1 | 1 | +$22 |
| 2022 Q4 | January 2023 | no | 4 | 1 | −$47 |
| 2023 Q1 | April 2023 | no | 3 | 2 | +$683 |
| 2024 Q1 | April 2024 | yes | 2 | 0 | −$16 |
| 2024 Q2 | July 2024 | yes | 4 | 3 | +$65 |
| 2024 Q4 | January 2025 | no | 3 | 2 | −$1,420 |
| 2025 Q1 | April 2025 | no | 5 | 4 | +$6,251 |
| 2025 Q2 | July 2025 | yes | 2 | 1 | −$4,499 |

- **Two quarters make the profit.** In the first quarters of 2022 and of 2025, GDPNow fell in the last week and the advance estimate was below zero. The rule's no positions there gained $14,225. The other eight quarters lost $5,442 together. Both large gains came when imports jumped, which GDPNow takes in from the trade data of the last weeks. Two quarters in ten are too few to tell a lag from luck.
- **The largest losses are on the far side of the print.** In the second quarter of 2025, GDPNow rose, and the rule bought yes at 3.0% at 28c. The advance estimate was 3.0%, which is not above the threshold, so yes paid nothing and lost $6,476. In the fourth quarter of 2024, no at 2.0% lost $4,144 when the print was 2.3%. A revision moves every threshold the same way, but it can't say on which side of a near threshold the print falls.
- **A fill can be outside the band.** The rule reads the band at the last trade before the decision, and fills at later trades. Three positions filled at 85c to 93c a contract.

**Note, 2026-12-14:** `kalshi-gdp-final-week-revision-agree` (draw-1214085602) is a second trial in this unit's family. The rerun record counts 2 trials, and its deflated Sharpe ratio is now 0.734. The verdict stays rejected.

## What it had to do without

- **The order book.** The replay fills only at later taker trades on the same side. The replay recorded 30 fills from 113 requests. The other 83 requests could include skipped repeats. With quotes, more orders would fill, and the exposure might pass the harness's least.
- **GDPNow's own daily path.** The rule reads the nowcast from ALFRED's vintages, each known from the day after its release, so a revision on the day before the advance estimate can come too late for the rule.
- **The trade data themselves.** The rule reads the trade report only through GDPNow. The Census Bureau's advance report on goods trade and inventories would let the rule act on the day of the report.

## Literature

The thesis cites Ottaviani and Sørensen (2015), which #1682 already covers, and Higgins (2014), which #1769 already covers. Wolfers and Zitzewitz (2004) has a page in `docs/literature/prediction-markets-survey.md`. So this unit opened no literature issue. Crossref lists no retraction of the main source.
