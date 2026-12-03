# Fade a day's large price move in Kalshi's Fed, CPI and payrolls markets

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
