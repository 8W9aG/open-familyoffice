# Follow a week's large price move in Kalshi's Fed, CPI and payrolls markets

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203120245`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The existing Kalshi units buy favourites by their price level (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`). This unit reads the change in a price instead, so it tests a different claim on the same contracts.

## In brief

- **Claim:** Kalshi Fed, CPI and payrolls prices underreact, so a week's large move continues.
- **Rule:** In a market's last 30 days, after a 15c move in a week, buy the side it favours at up to 85c with 2% of the bankroll, and hold it.
- **Result:** Sharpe +0.02 and +3.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 20.6%; rejected.

## The claim

When a Kalshi Fed, CPI or payrolls market's yes price moves far in one week, the price has not moved far enough. So buy the side that the move favours, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the equilibrium price underreacts to news when each trader can invest only a bounded amount of money. The traders who disagree with the news stay in the market, and the marginal trader's prior moves against the news. So prices move part of the way at first and keep moving the same way later: momentum before any reversal. Kalshi caps each position and most of its traders are retail with small bankrolls, which fits the model's bound. The losers are the traders who keep betting against news, for example a no buyer who holds on to a prior that the next CPI print will be low after a hot nowcast.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. Its abstract states: "the competitive equilibrium price underreacts to information when there is a bound to the amount of money" that traders can invest, and "underreaction results in initial momentum and then reversal in the long run".
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED` (the Fed's target rate after each FOMC meeting), `KXCPI` (US CPI, month on month) and `KXPAYROLLS` (US nonfarm payrolls), with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped, so a stale price is not read as a move.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing. The cap keeps the rule off the favourites, which the other units test, and keeps a gain of at least 15c a contract.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that a large move favours wins more often than its price says, by a few cents a contract, enough to pay the taker's fee: a return on the bankroll a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would point the other way: to overreaction, or to the reversal that the model also predicts.

## The test

`scripts/backtest.py kalshi-momentum` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026. It ran three times, with the same rule and the same result: after the `wanted` list was added to the spec, and after the module's docstring was edited for the linter. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_momentum.py`, with its tests in `tests/test_kalshi_momentum.py`.

## The result

**Rejected.** The bankroll earned +4.0% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.07, its drawdown 20.5%, and its mean gross exposure 1.8% (`backtests/kalshi-momentum.json`). The deflated Sharpe ratio is 0.56 against the level of 0.95, and StepM doesn't reject. The mean excess over bills is above 0, but only just: 0.0017% a day. Of 1,296 orders, 288 filled at later taker trades. Fees were 5.3% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess above 0, Sharpe +0.48 on that check's basis.

The thesis did not hold as a whole. 280 positions settled. Their side won 59.3% of the time at a mean cost of 59.5c a contract with the fee, and they earned +1.0% on each dollar staked: about the fee's cost of the edge. The three series differ a lot (wins are positions that paid anything; the return is on the dollars staked):

| Series | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI | 153 | 60.2c | 68.0% | +25.2% |
| Payrolls | 106 | 59.3c | 50.0% | -17.8% |
| Fed | 21 | 55.3c | 42.9% | -51.5% |

On CPI, the move was followed by more: both sides earned, falls (+43.1%) more than rises (+7.6%). On payrolls, falls reversed (-43.3%) and rises held (+15.4%). The Fed markets moved far in a week only 21 times inside their last month, and most of those moves reversed. One reading is that CPI's move comes from public nowcasts that keep updating through the month, which the model's underreaction fits, while a payrolls or Fed move is often noise in thin trading. That split was not in the thesis, and choosing CPI alone now would be fitted to this result: a CPI-only rule would have to be a new trial in this family.

## What it had to do without

- Trades alone, not the order book. A move is read from the last trades, which may be one small trade. The replay recorded 288 fills from 1,296 requests. The other 1,008 requests could include skipped repeats.
- No news. The rule can't tell a move on news, such as a CPI nowcast update, from a move on one trader's order. The model's underreaction is to information, so the test mixes the two.
- A short sample with no crisis, and few Fed positions.

## Literature

- Issue #1682: a review of Ottaviani and Sørensen (2015).
