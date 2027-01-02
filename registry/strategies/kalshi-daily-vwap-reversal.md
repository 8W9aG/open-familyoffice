# Fade a day's large move in Kalshi's Fed, CPI and payrolls markets, read from each day's volume-weighted price

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** A day's 10c move in a Kalshi macro market's volume-weighted price, on 100 contracts a day, goes too far.
- **Rule:** In a market's last 30 days, after such a move, buy the side the move went against, from 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe +0.55 and +6.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.3%; rejected.

## The claim

When the volume-weighted yes price of a Kalshi Fed, CPI or payrolls market over the last day is 10c or more from its volume-weighted price over the day before, and each day traded at least 100 contracts, the price has moved too far. So buy the side that the move went against, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## What it revises

This is a revision of `kalshi-daily-reversal`, a new trial in its family. That unit read a day's move from two single trades: the last trade before the decision and the last trade a day earlier. It earned +6.6% a year against bills' +3.7%, but its deflated Sharpe ratio was 0.77, under the level of 0.95, so it was rejected. Its write-up gives the failure:

- One small trade can make a 10c move, so many of its moves were one print, not a change in what the market thought.
- The unweighted mean return of a position was −8.3%, while the return on each dollar staked was +10.7%. The small fills in thin markets lost, and the large fills in active markets earned.
- 433 of its 707 orders found no later taker trade on their side within the day, and did not fill.

This revision changes how the move is read, and nothing else that the earlier result could choose. It reads each day's price as the volume-weighted mean of that day's trades, and it fades a move only when both days traded at least `min_contracts` contracts. A move that one small print makes is then not a move. An active market is also one with later taker trades to fill against. It does not choose series: the earlier unit's split, where Fed lost and CPI and payrolls earned, was found after its test, so all three series stay.

## The mechanism

Sung et al. (2019) studied 6,058 markets on a betting exchange. They found that rising odds lead to under-estimates and falling odds to over-estimates, and that "the relationship is consistent with participants over-reacting to price movements". The over-reaction is to a price move that the participants see. A move that the day's trading as a whole makes, in volume, is the move that they see and act on. A single last print, often a few contracts, is noise in a thin market, and may reverse for no reason that the mechanism gives. The traders who lose to the rule are those who buy after a broad move at the moved price. The rule takes the reversal as a taker, so the reversal must be large enough to pay the taker's fee.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It was published in 2019, the volume's year. The page that could be read states no sample period, so the spec gives no sample end, and the backtest is split at its publication. Its literature issue is #1743.
- `kalshi-daily-reversal`, this family's first unit, whose write-up gives the failure above.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Days: the last day is the `lookback` = 1 day before the decision; the day before is the `lookback` days before that. A trade at the boundary between them is in the earlier day.
- Prices: p is the volume-weighted mean yes price of the trades in the last day, and p0 is that of the trades in the day before. A market where either day traded fewer than `min_contracts` = 100 contracts is skipped.
- Side: only when p is from 1 − `cap` = 0.15 to `cap` = 0.85. If p − p0 ≥ `move` = 0.10, buy no. If p0 − p ≥ `move`, buy yes. Else buy nothing. Each value is rounded to the cent.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The 100 contracts and the 10c move are fixed before the test. 100 contracts are at most $100 of yes and no together, a few times the size of the small prints that the earlier write-up names, and well under a day's volume in an active macro market. They are not chosen from the earlier unit's results.

## The result expected, and what refutes it

Expected: fewer orders than the earlier unit, more of them filled, and a return on each dollar staked and on each position that is above 0 after fees. The bankroll's return is a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If it is not better than `kalshi-daily-reversal` on the deflated Sharpe ratio, reading the move from the day's volume did not repair what failed there.

## The test

`scripts/backtest.py kalshi-daily-vwap-reversal` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`). The data are Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026, from the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_daily_vwap_reversal.py`, which takes the band and the side from the first unit's code, and its tests are in `tests/test_kalshi_daily_vwap_reversal.py`. It is the family's second trial, so `scripts/backtest.py kalshi-daily-vwap-reversal --family` also ran `kalshi-daily-reversal` again, which now counts 2 trials. Its verdict did not change. The split by series below came from the same replay, run on each series' contracts alone. It is a reading of the result, not a further trial.

## The result

**Rejected.** The bankroll earned +6.1% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.53 and its drawdown 3.3% (`backtests/kalshi-daily-vwap-reversal.json`). The deflated Sharpe ratio is 0.87 over the family's 2 trials, against the level of 0.95, and StepM does not reject. The mean gross exposure was 0.66%, under the harness's least of 1%, so the position check also fails: most of the return is the bill rate. The mean excess over bills is above 0: 0.0066% a day. Of 213 orders, 118 filled at later taker trades. Fees were 3.1% of the starting capital. The whole span is after the source's publication in 2019, so the `after the source` check reads the same run: mean excess above 0, and Sharpe +1.32 on that check's basis.

Against the first unit, which the same family rerun now scores at DSR 0.70 over 2 trials, the revision did what it was for, but not by enough:

| | `kalshi-daily-reversal` | this unit |
| --- | ---: | ---: |
| Orders | 707 | 213 |
| Filled | 274 (39%) | 118 (55%) |
| Unweighted mean return of a position | −8.3% | −3.4% |
| Sharpe | +0.30 | +0.53 |
| Drawdown | 14.5% | 3.3% |
| Deflated Sharpe ratio | 0.70 | 0.87 |

Reading the move from a day's volume removed most of the single-print moves, and more of the orders that were left could fill. The return on the bankroll fell a little, as the exposure fell by half, and the risk fell more. The thesis held in sign but not in strength: the mean excess is above 0, but the deflated Sharpe ratio is under its level. The three series differ (wins are positions that paid anything; the return is each position's mean, unweighted):

| Series | Orders | Positions | Won | Mean return of a position |
| --- | ---: | ---: | ---: | ---: |
| CPI | 142 | 79 | 40.5% | −23.1% |
| Payrolls | 29 | 21 | 81.0% | +86.9% |
| Fed | 42 | 15 | 46.7% | −25.9% |

Payrolls earned the whole edge, from 21 positions. CPI, which earned the most on each dollar in the first unit, lost here. A day's broad CPI move held more often than it reversed, as `kalshi-momentum` found for a week's CPI move. To trade payrolls alone now would be fitted to two results from the same data. Such a rule would be a third trial in this family, and its 21 positions are too few to judge.

## What it had to do without

- No historical order book. The move is read from trades, and 95 of 213 orders found no later taker trade on their side within the day, and did not fill.
- No news feed in the replay. A broad move on the day of a CPI release is news, which the mechanism does not say reverses, and the rule cannot tell it from order pressure.
- The 100-contract least is fixed by reasoning, not by the data. A higher least would leave fewer orders, and the exposure is already under 1%.
- The source studied a betting exchange, not Kalshi, and the page that could be read states neither its sample period nor the horizon of the overreaction.

## Literature

- Sung et al. (2019): #1743. No new source was cited.
