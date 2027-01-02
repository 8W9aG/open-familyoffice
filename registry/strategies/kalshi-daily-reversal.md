# Fade a day's large price move in Kalshi's Fed, CPI and payrolls markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** A day's 10c move in a Kalshi Fed, CPI or payrolls market goes too far, so the side against it is too cheap.
- **Rule:** In a market's last 30 days, after a day's move of 10c or more, buy the side the move went against, from 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe -0.07 and +2.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 16.8%; rejected.

## The claim

When a Kalshi Fed, CPI or payrolls market's yes price moves 10c or more in one day, the price has moved too far. So buy the side that the move went against, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Sung et al. (2019) studied 6,058 markets on a betting exchange. They found that the trend in a market's odds is systematically related to the accuracy of the probability that the odds imply: rising odds lead to under-estimates and falling odds to over-estimates. Their abstract states that "the relationship is consistent with participants over-reacting to price movements". On Kalshi, a one-day move in a thin macro market is often one trader's order that walks the book, or a chase of a headline. Once that pressure stops, the price drifts back. The traders who lose to the rule are those who buy after the move at the moved price. The maker who supplies them may earn the same reversal. This rule takes it as a taker, so the reversal must be large enough to pay the taker's fee.

The repo's own `kalshi-momentum` (a week's 15c move, followed) found that payrolls and Fed moves mostly reversed while CPI moves continued. That split was found after its test, so this rule does not choose by series: it trades all three, as that unit did. A daily lookback and a 10c move are fixed before this test. They follow the draw's daily horizon, and are not chosen from that unit's results.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It was published in 2019, the volume's year. The page that could be read states no sample period, so the spec gives no sample end, and the backtest is split at its publication.
- Ottaviani and Sørensen (2015), through `kalshi-momentum`: their model predicts underreaction first and reversal later. This rule tests the other side of that unit.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 1 day earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Side: only when p is from 1 − `cap` = 0.15 to `cap` = 0.85. If p − p0 ≥ `move` = 0.10, buy no. If p0 − p ≥ `move`, buy yes. Else buy nothing. The band keeps either side at 85c or less, so a win pays at least 15c a contract.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side against a day's large move wins more often than its price says, by enough to pay the taker's fee: a return on the bankroll a little above bills, and a positive return on each dollar staked.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would mean that a day's move holds or continues, as `kalshi-momentum` found for CPI.

## The test

`scripts/backtest.py kalshi-daily-reversal` ran the rule twice, with the same result: before and after the `wanted` list was added to the spec. It ran through the contract replay (`open_familyoffice/betting/event_replay.py`). The data are Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026, from the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_daily_reversal.py`, and its tests are in `tests/test_kalshi_daily_reversal.py`. The split by series below came from the same replay, run on each series' contracts alone. It is a reading of the result, not a further trial.

## The result

**Rejected.** The bankroll earned +6.6% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.30, its drawdown 14.5%, and its mean gross exposure 1.3% (`backtests/kalshi-daily-reversal.json`). The deflated Sharpe ratio is 0.77, against the level of 0.95, and StepM does not reject. The mean excess over bills is above 0: 0.0091% a day. Of 707 orders, 274 filled at later taker trades. Fees were 5.4% of the starting capital. The whole span is after the source's publication in 2019, so the `after the source` check reads the same run: mean excess above 0, and Sharpe +0.62 on that check's basis.

The thesis held in sign but not in strength. 268 positions settled. They cost 48.9c a contract with the fee, and earned +10.7% on each dollar staked. Each position was 2% of the bankroll at most, but a fill takes only the size of the later taker trades. So positions differ a lot in size. The unweighted mean return of a position was −8.3%, and 51.1% of positions paid. So the small fills in thin markets lost, and the large fills in active markets earned. The three series differ (wins are positions that paid anything; the return is on the dollars staked):

| Series | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | ---: | ---: | ---: | ---: |
| CPI | 142 | 46.1c | 45.8% | +16.5% |
| Payrolls | 107 | 53.6c | 59.8% | +13.0% |
| Fed | 19 | 46.6c | 42.1% | −18.1% |

This does not agree with `kalshi-momentum`'s split. There, a week's CPI move continued. Here, a day's CPI move reversed, in dollar terms. One reading: a large move in a single day is often one order's pressure, which reverses; a week's move is news, which holds. The two units read different moves, so they do not refute each other. The Fed markets seldom moved 10c in a day inside their last month. Their 19 positions are too few to judge. To choose CPI and payrolls alone now would be fitted to this result. Such a rule would be a new trial in this family.

## What it had to do without

- No historical order book. The rule reads a move from the last trade on each day, and one small trade can make a 10c move. Of 707 orders, 433 found no later taker trade on their side within the day, and did not fill.
- No news feed in the replay. The rule cannot tell a move on a release or a nowcast from a move on one order, which is what the mechanism says reverses.
- The source studied a betting exchange, not Kalshi, and the page that could be read states neither its sample period nor the horizon of the overreaction.

## Literature

- Sung et al. (2019): #1743.
