## In brief

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

- **Claim:** A Kalshi Fed, CPI or payrolls price that moves 10c or more in an hour goes too far.
- **Rule:** Each hour, in a market's last 30 days, buy the side that fell 10c or more in the hour, at 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe +0.02 and +3.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.2%; rejected.

## The claim

When a Kalshi Fed, CPI or payrolls market's price moves by 10c or more within one hour, the move goes too far. Buy the side that fell within the hour, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

A thin book moves far on one hour's order flow. Traders who react to a headline, or to the move itself, take what liquidity there is and push the price past the probability that the news supports. The losers are those who chase the jump and pay for immediacy. The winners are those who supply the other side after it. This is an overreaction in one hour, not a slow drift. So it differs from `kalshi-hourly-dip-buy`, which buys a five-day low whatever the size or speed of the fall, and from `kalshi-momentum`, which follows a week's move of 15c.

Two earlier results point both ways. `kalshi-momentum` found that a week's large move in payrolls and Fed markets mostly reversed, and that one in CPI markets continued. `kalshi-large-taker-follow` lost 3.0% a year when it followed a day's large taker trades. That supports a fade of flow. But `kalshi-hourly-dip-buy` lost when it bought a side at its low, which goes against a fade. The rule was fixed before the test, over all three series, so that no choice of series fits the result.

## The sources

- Sung, McDonald, Johnson, Tai and Cheah (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", European Journal of Operational Research 272(1), 389–405, doi 10.1016/j.ejor.2018.06.024. This is the idea's source. The thesis read none of its text: the publisher's page and the repository refused the fetch. So its sample end and its publication day are not given, and the spec has no `source`. Issue #1743 asks for it to be reviewed. The claim gave its authors as Restocchi, McGroarty and Gerding, from memory, with another DOI. That was wrong, and it was corrected after the claim. The rule didn't change.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Now: the market's last trade must be in the last `fresh` = 1 hour. Its yes price is p.
- Before: q is the yes price of the market's last trade strictly before `fresh` before the decision. That trade must be in the `base` = 24 hours before the decision, so that the move is a fast one. A market with no such trade is skipped.
- Jump: when p − q ≥ `move` = 0.10, yes rose, and the rule buys no. When q − p ≥ 0.10, yes fell, and the rule buys yes. Prices are rounded to the cent first.
- Price band: only a side priced from `low` = 0.15 to `high` = 0.85 at p. This keeps the rule off the favourites and longshots, which the favourites units test.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one hour. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that fell 10c or more in an hour wins more often than its price says, by a few cents a contract, enough to pay the taker's fee: a return on the bankroll a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would say that the jump was news that the price hadn't yet fully taken in, not an overreaction.

## The test

`scripts/backtest.py kalshi-hourly-jump-fade` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026. The replay decided each hour. Positions are marked and settled at 00:00 UTC, so the returns are daily (1,981 periods). The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_hourly_jump_fade.py`, with its tests in `tests/test_kalshi_hourly_jump_fade.py`.

One detail of the rule was fixed while its tests were written, before the run: the price before is the last trade strictly before `fresh` before the decision. So a last trade exactly an hour old can't be its own price before.

## The result

**Rejected.** The bankroll earned +3.7% a year, the same as bills' +3.7% a year. Its Sharpe ratio was +0.02, its drawdown 6.2%, and its mean gross exposure 0.47% (`backtests/kalshi-hourly-jump-fade.json`). The deflated Sharpe ratio is 0.52 against the level of 0.95, and StepM doesn't reject. The mean excess over bills is just above 0, at 0.000002 a day. The exposure is under the harness's least of 1%, so the returns are mostly the bill rate. Of 1,074 orders, 177 filled at later taker trades within the hour. Fees were 1.6% of the starting capital. The spec has no `source`, so there is no `after the source` check.

The thesis did not hold over the bankroll, though the positions earned a little. Of the 177 positions, 173 settled. Their side won 56.6% of the time at a mean cost of 49.0c a contract with the fee, and they earned +1.3% on each dollar staked. That is too little, on too little money, to beat bills. By series and side (wins are positions that paid anything; the return is on the dollars staked):

| Series | Side | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- | --- |
| CPI | yes | 48 | 40.9c | 47.9% | +11.2% |
| CPI | no | 43 | 72.8c | 55.8% | +8.1% |
| Payrolls | yes | 35 | 54.0c | 74.3% | +35.3% |
| Payrolls | no | 32 | 51.8c | 56.2% | -37.9% |
| Fed | yes | 5 | 62.0c | 40.0% | -4.9% |
| Fed | no | 10 | 33.4c | 50.0% | -20.7% |

A fade of CPI jumps earned on both sides, +9.6% a dollar over 91 positions. That goes against `kalshi-momentum`, where a week's CPI move continued, so a fast CPI jump may differ from a slow one. On payrolls, a fall of yes was faded at a profit and a rise of yes at a loss of the same size. The net was -0.4%. That split was not in the thesis, and with 35 and 32 positions it is too small to build on: a rule fitted to it would be a fitted trial. The Fed markets lost on 15 positions. The result agrees in sign with `kalshi-daily-reversal` (PR #1741), which faded a day's 10c move and earned +10.7% a dollar but was also rejected. A fade earns something on the positions it fills, but it fills too few to move the bankroll.

## What it had to do without

- Trades alone, not the order book. A jump is read from the last trade, which may be one small trade. Most orders (897 of 1,074) found no later taker trade on their side within the hour, because a fade buys the side that takers were selling.
- No exit before settlement. An overreaction may revert within hours, but this replay holds each contract to its payout, so it tests the price against the chance of winning, not the bounce.
- Polymarket. The draw suggested Polymarket's daily Bitcoin markets, which the replay can't read yet (#1490), and no Polymarket series is staged.
- A short sample with no crisis, and few Fed positions.

## Literature

- Sung et al. (2019) is already issue #1743, opened for `kalshi-daily-reversal`. A comment there adds this unit's result, so no new issue was opened.
