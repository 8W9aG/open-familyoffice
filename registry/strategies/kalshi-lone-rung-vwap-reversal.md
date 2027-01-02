# Fade a quiet day's large move in a Kalshi Fed, CPI or payrolls threshold when its neighbours on the ladder did not share it

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1224231155`: a revise draw for a daily strategy in the prediction markets market. It revises `kalshi-daily-reversal`, as the fourth trial in that family. This thesis was written before any test.

## In brief

- **Claim:** A quiet day's 10c move in one Kalshi macro threshold goes too far when the thresholds next to it did not share it.
- **Rule:** In a market's last 30 days, after such a move, buy the side it went against, from 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.77 and +6.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.9%; rejected.

## What failed before

- `kalshi-daily-reversal` read a day's move from two single trades. The move was often one small print. It was rejected.
- `kalshi-daily-vwap-reversal` read the move from each day's volume-weighted price, on at least 100 contracts a day. The mean position still lost 3.4%, and it was rejected.
- `kalshi-quiet-day-vwap-reversal` also left out the days with a CPI, payrolls or FOMC release. It did best, but it was rejected. Its CPI positions lost 16.9% on average and its Fed positions lost 23.8%. Its write-up gives the reason that is left: news that no calendar gives, such as a Fed speech or a producer-price release, still passes as a quiet day.

This revision keeps every part of the third trial and adds one test of news. The test reads the ladder's own prices, so it needs no calendar and no news feed. It does not drop the CPI or Fed series, because that choice would be fitted to the earlier results.

## The claim

A quiet day's 10c move in the volume-weighted price of one Kalshi threshold goes too far when the thresholds next to it did not share most of it. So the side that the move went against is too cheap. The return on the bankroll, after Kalshi's taker fee, is above the bill rate.

## The mechanism

Each event of these series is a ladder of markets, such as "above 0.2%" and "above 0.3%". One number settles them all. News about that number moves the whole distribution, so it moves thresholds that are next to each other together. One trader's order in one threshold moves only that threshold. Such a move carries little news, and it leaves the ladder out of line. Other traders then have a reason to push the price back. Those who lose to the rule are the traders who pressed one threshold and those who chased them.

There is evidence against the claim in this repo. `kalshi-ladder-vwap-momentum` tested the sign of the rest of the ladder over a week. It found that almost every 15c weekly move was shared in sign. So the sign separates little. This rule uses the size of the neighbours' move in place of its sign, and the span is a day, in which one order weighs more. If lone moves are also rare within a day, the rule trades little and can't pass.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It is the source of the family's idea. It was published in 2019. The page that the first trial could read states no sample end, so none is given. Issue #1743 asks for its review.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so the edge must pay a taker's fee.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: simple contrarian rules lost on 244 other Kalshi contracts. This is evidence against the claim. Those rules did not compare the thresholds of one ladder.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` says that the graph has no edge to or from `KALSHI-FED`, because the series has no price. No report exists for `KALSHI-CPI` or `KALSHI-PAYROLLS`. The thesis uses no graph edge.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Quiet: no decision is made when a CPI release, an Employment Situation release or an FOMC statement fell in the two days before it.
- Move: p is the volume-weighted mean yes price of the last `lookback` = 1 day, and p0 is that price for the day before it. A market is skipped when either day traded fewer than `min_contracts` = 100 contracts.
- Side: only when p is from 1 − `cap` = 0.15 to `cap` = 0.85. If p − p0 ≥ `move` = 0.10, the side is no. If p0 − p ≥ `move`, the side is yes.
- Ladder: the markets whose ids are the same once the threshold at the end is taken off. The neighbours are the nearest lower and the nearest higher threshold of the ladder that also have both p and p0. One neighbour is enough. A market with no neighbour is not bought, because the rule can't tell whether its move was news.
- Lone move: the mean of the neighbours' p − p0, divided by the market's own p − p0, must be under `shared` = 0.5. So the neighbours shared less than half of the move, or moved the other way.
- Stake: `stake` = 5% of the bankroll per market, as in the third trial.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

`shared` = 0.5 is fixed by reasoning: at that value, most of the move belongs to the one threshold. No other value is tried.

## The result expected, and what refutes it

Expected: fewer orders than the third trial's 134, a mean return of a position above 0 after fees, and smaller losses on CPI and Fed positions than in that trial.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the unit over the family's 4 trials. The revision is also refuted if its mean return of a position is not above the third trial's: then the ladder did not separate order pressure from news.

## The test

`scripts/backtest.py kalshi-lone-rung-vwap-reversal --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`). The data are Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 24 December 2026, and the three `macro-calendar` series. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_lone_rung_vwap_reversal.py`. It takes the orders of `kalshi-quiet-day-vwap-reversal` and drops those that fail the ladder test. Its tests are in `tests/test_kalshi_lone_rung_vwap_reversal.py`. `--family` also ran the three earlier members again to the same day, so each record now counts 4 trials. No earlier verdict changed.

The splits by series and by ladder below come from separate replays on the same data and run time, after the test. They are readings of the result, not further trials.

## The result

**Rejected, and the revision is refuted by its own test.** The bankroll earned +6.9% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.77 and its drawdown 4.9% (`backtests/kalshi-lone-rung-vwap-reversal.json`). These figures are net of costs and before UK tax. The deflated Sharpe ratio is 0.82 over the family's 4 trials, against the level of 0.95, and that check alone rejects the unit. StepM rejects a zero alpha at a family-wise error of 10%. The excess over bills after costs and UK tax passes, with a one-sided p of 0.054. Of 70 orders, 45 filled at later taker trades. The mean gross exposure was 0.36%, and fees were 2.3% of the starting capital. The whole span is after the source's publication in 2019, so the `after the source` check reads the same run: the mean excess is above 0.

Against the earlier members, on the same data and each over 4 trials:

| | `kalshi-daily-reversal` | `kalshi-daily-vwap-reversal` | `kalshi-quiet-day-vwap-reversal` | this unit |
| --- | ---: | ---: | ---: | ---: |
| Orders | 708 | 213 | 134 | 70 |
| Filled | 270 | 118 | 83 | 45 |
| A year | +2.7% | +6.1% | +8.3% | +6.9% |
| Sharpe | -0.07 | +0.55 | +0.68 | +0.77 |
| Drawdown | 16.8% | 3.3% | 7.1% | 4.9% |
| Deflated Sharpe ratio | 0.14 | 0.65 | 0.77 | 0.82 |

The Sharpe ratio is the family's best, but the ladder test is not the reason. The thesis said that a lone move is order pressure, which reverses, and that a shared move is news, which holds. The third trial's orders, split by what the ladder said, show the opposite order. The mean return is each position's, unweighted. The last column is the net result over the dollars staked, with fees:

| The third trial's orders | Orders | Positions | Won | Mean return of a position | Return on each dollar |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lone moves (this unit) | 70 | 45 | 53.3% | -3.1% | +27.7% |
| Moves that the neighbours shared | 47 | 38 | 55.3% | +20.5% | +56.7% |
| No neighbour with a price | 17 | 8 | 37.5% | -51.3% | -82.6% |

These three rows are three separate replays, so a market can be in more than one row, and their positions sum to more than the third trial's 83. The shared moves, which the rule dropped, reversed at least as well as the lone ones. The mean return of a position was -3.1%, against +5.5% in the third trial, and the thesis named that comparison as a refutation. The rule's higher Sharpe ratio is more likely to come from the markets with no priced neighbour, which it also dropped and which lost. That group has 8 positions, so it is no ground for a new rule.

By series:

| Series | Orders | Positions | Won | Mean return of a position | The same in `kalshi-quiet-day-vwap-reversal` |
| --- | ---: | ---: | ---: | ---: | ---: |
| CPI | 34 | 26 | 46.2% | -21.6% | -17.0% |
| Payrolls | 10 | 7 | 85.7% | +91.0% | +98.4% |
| Fed | 26 | 12 | 50.0% | -17.5% | -23.8% |

CPI positions lost more than before, and Fed positions lost a little less. So news that the ladder shares does not explain the CPI loss. `kalshi-ladder-vwap-momentum` reached the same place from the other side: there, the shared Fed moves reversed. In both units, how much of the ladder moved does not tell news from order pressure.

The gain is also narrow. The 70 orders sit on 41 ladders. The five best positions earned $22,104 on the starting capital of $100,000, which is more than the whole net gain of $21,426. Of that gain, $15,153 came from positions that settled in 2026.

## What it had to do without

- No historical order book. The fill is read from trades. The replay recorded 45 fills from 70 requests. The other 25 requests could include skipped repeats.
- A neighbour's price is also read from trades. A neighbour that traded only early in the day looks as if it did not move, so some "lone" moves may be news that the neighbour's trades had not shown yet.
- A small sample: 45 positions, no crisis, and only 7 payrolls positions.
- The source studied a betting exchange, not Kalshi. The page that could be read states neither its sample period nor the horizon of the overreaction.

## Literature

- Sung et al. (2019): #1743, still open. No new source was cited, and no web search was made in this unattended run.
