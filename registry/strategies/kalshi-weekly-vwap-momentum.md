# Follow a week's large move in Kalshi's Fed, CPI and payrolls markets, read from each week's volume-weighted price

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1204073748`: a revise draw for a monthly strategy in the prediction markets market. It revises `kalshi-momentum`, as a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** A week's 15c move in Kalshi's Fed, CPI and payrolls prices continues when it is read from volume-weighted prices on 100 contracts a week.
- **Rule:** In a market's last 30 days, after a 15c move in the weekly volume-weighted price, buy the side it favours at up to 85c with 2% of the bankroll, and hold it.
- **Result:** Sharpe +0.05 and +3.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.7%; rejected.

## The claim

`kalshi-momentum` read a week's move from two single trades: the last trade now and the last trade a week earlier. One small trade can make that move, and the model that the rule rests on is about underreaction to information, not to one order. So read the move from the volume-weighted mean yes price of each of two weeks, and follow it only when each week traded at least 100 contracts. Then the side that the move favours wins more often than its price says, by more than Kalshi's taker fee, and the return on the bankroll is above the bill rate.

## What failed in kalshi-momentum

- Its result was Sharpe +0.07 and +4.0% a year against bills' +3.7%, rejected. Its positions earned +1.0% on each dollar staked, about the fee's cost of the edge.
- CPI moves continued (+25.2% on each dollar), but payrolls (−17.8%) and Fed (−51.5%) moves reversed. The write-up's reading was that many payrolls and Fed moves were noise in thin trading, and it named "a move read from the last trades, which may be one small trade" as a thing the unit did without.
- The replay recorded 288 fills from 1,296 requests. The other 1,008 requests could include skipped repeats.

This revision changes only how the move is read. It keeps all three series, the 30-day window, the 15c move, the 85c cap and the 2% stake. It doesn't choose CPI alone, because that choice would be fitted to the earlier result.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the price underreacts to news when each trader can invest only a bounded amount of money. The traders who disagree with the news stay, so the price moves part of the way and keeps moving the same way. A move in the volume-weighted price over a week, on at least 100 contracts each week, is a move at which many contracts changed hands. It is more likely to be the market's response to news than a move of the last trade, which one small order can make. So the volume-weighted move keeps the underreaction that the model predicts and drops more of the noise, which reverses. The losers are the traders who keep betting against the news. A market that trades more each week also has more later taker trades, so more orders fill.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.
- `kalshi-daily-vwap-reversal` reads a day's move from volume-weighted prices in the same way, with the same 100-contract least, for the opposite claim on a shorter horizon.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the volume-weighted mean yes price of the market's trades in the last `lookback` = 7 days, and p0 is that price for the 7 days before them. A trade at the start of a span is not in it; a trade at its end is. A market is skipped when either span traded fewer than `min_contracts` = 100 contracts.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a mean excess return over bills above 0, with a higher return on each dollar staked than `kalshi-momentum`'s +1.0%, and fewer payrolls and Fed positions that reverse.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. It is also refuted as a revision if the return on each dollar staked is not above `kalshi-momentum`'s +1.0%: then reading the move from volume did not remove the noise.

## The test

`scripts/backtest.py kalshi-weekly-vwap-momentum` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 4 December 2026. The data are the stored pull that `kalshi-momentum` read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_weekly_vwap_momentum.py`, which uses `kalshi-daily-vwap-reversal`'s volume-weighted price and `kalshi-momentum`'s side. Its tests are in `tests/test_kalshi_weekly_vwap_momentum.py`. Then `--family` ran `kalshi-momentum` again, so that its record counts the two trials of the family. Its verdict didn't change.

## The result

**Rejected.** The bankroll earned +3.8% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.04, its drawdown 4.7%, and its mean gross exposure 1.23% (`backtests/kalshi-weekly-vwap-momentum.json`). The deflated Sharpe ratio is 0.53 over the family's 2 trials, against the level of 0.95, and StepM doesn't reject. The mean excess over bills is above 0, but only just: 0.0006% a day. Of 999 orders, 177 filled at later taker trades. Fees were 3.1% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess above 0, Sharpe +0.73 on that check's basis.

The thesis did not hold. The return on each dollar staked fell from `kalshi-momentum`'s +1.0% to +0.3%, so the revision is refuted by its own test. 172 positions settled. Their side won 68.6% of the time, against 59.3% before, but the sides that won were dearer, and the Fed positions lost more. By series (wins are positions that paid anything; the return is on the dollars staked; the counts come from a separate replay of the same rule):

| Series | Positions | Won | Return on each dollar | `kalshi-momentum` |
| --- | --- | --- | --- | --- |
| CPI | 121 | 74.4% | +10.4% | +25.2% |
| Payrolls | 33 | 63.6% | +40.4% | -17.8% |
| Fed | 18 | 38.9% | -64.8% | -51.5% |

The volume rule did what it was meant to do on payrolls: it dropped 73 of the 106 payrolls positions, and the 33 that stayed earned +40.4% where all of them had lost 17.8%. That fits the reading that thin payrolls moves were noise. But on CPI it dropped the moves that had earned the most, and the Fed moves that stayed reversed even more. The Fed markets moved 15c in a week on volume only 18 times, and 11 of those lost: a move in a Fed market in its last month seems to be news that the price takes in at once, or overshoots, not news that it underreacts to. The three series' results are too small and too mixed to choose one without fitting: a rule that drops the Fed series would be a new trial in this family.

## What it had to do without

- Trades alone, not the order book. The volume-weighted price is a better read of the week than one trade, but 822 of 999 orders still found no later taker trade on their side within a day.
- No news. The rule still can't tell a week's move on news, such as a CPI nowcast or an FOMC speech, from a week of one-sided order flow.
- A short sample with no crisis, and only 18 Fed positions.

## Literature

- Issue #1682 (open): a review of Ottaviani and Sørensen (2015). No new source was read for this revision.
