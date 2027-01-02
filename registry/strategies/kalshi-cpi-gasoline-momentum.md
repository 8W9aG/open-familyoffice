# Follow a week's large move in Kalshi's CPI markets when retail gasoline moved the same way

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1204125924`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-momentum` followed every 15c weekly move in Kalshi's Fed, CPI and payrolls markets. It was rejected: Sharpe +0.07, with +4.0% a year against bills' +3.7%. Its write-up found that it could not tell a move on news from a move on one trader's order, because the rule read no news. Its `wanted` list asks first for an inflation nowcast. The CPI positions earned +25.2% on each dollar staked, and the payrolls and Fed positions lost. That write-up says that a CPI-only rule must be a new trial in the family. This unit is that trial, with a news filter added before the test. So the choice of CPI comes partly from the earlier result, and the family's deflated Sharpe ratio counts that.

## In brief

- **Claim:** A week's 15c move in Kalshi's CPI prices continues when the week's retail gasoline price moved the same way.
- **Rule:** In a market's last 30 days, after a 15c move in a week, buy the side it favours at up to 85c with 2% of the bankroll if gasoline moved that way, and hold it.
- **Result:** Sharpe +1.14 and +7.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.8%; rejected.

## The claim

In Kalshi's CPI markets, a week's large move in the yes price continues when the news that drives month-on-month headline CPI moved the same way in the same week. The news here is the US retail gasoline price. So buy the side that the move favours only when the gasoline price moved the same way, and hold it to settlement. The return on the money staked, after Kalshi's taker fee, is above the bill rate.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the price underreacts to news when each trader can invest only a bounded amount of money. So a move on news continues. A move with no news, such as one large order in a thin market, has no reason to continue, and it can reverse. `kalshi-momentum` mixed the two kinds of move.

Gasoline is the largest source of month-to-month change in US headline CPI that is known before the release. Gasoline has a weight of about 3% to 4% in the CPI, but its price changes by several percent in a month. The Cleveland Fed's inflation nowcast reads oil and gasoline prices for this reason (Knotek and Zaman, 2014). The weekly retail gasoline price is public each Monday. A CPI market's move in the same direction as gasoline is probably a move on this news. The losers are the traders who sell into that news: those who hold on to their prior about the CPI print after gasoline has moved.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland Working Paper 14-03, 20 May 2014. This is the Cleveland Fed's nowcast. Its methodology page states that the nowcast reads "daily oil prices, weekly gasoline prices, and monthly CPI and PCE inflation readings", and that the weekly gasoline prices are EIA's retail prices.
- `kalshi-momentum`'s write-up: the move rule, its parameters, and its result by series.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. Each market's yes pays when the month's CPI change is above the market's threshold. The market's id names its reference month, such as `KXCPI-25MAR` for March 2025.
- Signal: FRED's `GASREGW`, the weekly US regular retail gasoline price (all formulations), from EIA, as each value was known at each decision.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: as in `kalshi-momentum`. p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Gasoline: g is the newest `GASREGW` value known at the decision that is dated in the reference month or before, and g0 is the value a week before g. The gasoline change is g − g0, the newest weekly change. When g is dated more than `gas_age` = 8 days before the decision, the market is skipped: the change is not news of the week, for example after the reference month ends. Each value is dated on a Monday and is public a day or two later, so 8 days keeps the newest change all week. (This replaces a first form of the rule that compared the values known at two times, which the replay can't give. It was changed before any test.)
- Side: if p − p0 ≥ `move` = 0.15, p ≤ `cap` = 0.85 and g − g0 > 0, buy yes. If p0 − p ≥ `move`, p ≥ 1 − `cap` = 0.15 and g − g0 < 0, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: fewer positions than `kalshi-momentum`'s 153 CPI positions, but a higher win rate and a higher return on each dollar staked than those positions' +25.2%. The bankroll's return is above bills, but by little, because the exposure is small.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The news filter is refuted if the positions that it keeps earn less on each dollar than the CPI positions of `kalshi-momentum`.

## The test

`scripts/backtest.py kalshi-cpi-gasoline-momentum` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `CPI` and `KXCPI` markets, from July 2021 to 4 December 2026. These are the stored markets that `kalshi-momentum` read. The gasoline price is FRED's `GASREGW`, read from ALFRED's vintages: each weekly value is known from the day after its Monday date. It is a new ticker (`registry/tickers/GASREGW.yaml`), and its first pull is on the Volume. The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_cpi_gasoline_momentum.py`, with its tests in `tests/test_kalshi_cpi_gasoline_momentum.py`. The family's other three trials were run again, so that each record counts four trials. No verdict changed.

## The result

**Rejected.** The bankroll earned +8.2% a year, against bills' +3.7% a year. Its Sharpe ratio was +1.10, its drawdown 3.8%, and its mean gross exposure 1.1% (`backtests/kalshi-cpi-gasoline-momentum.json`). StepM rejects a mean excess of zero at a family-wise error of 10%. But the deflated Sharpe ratio is 0.935 against the level of 0.95, over the family's four trials, so the harness rejects it. Of 502 orders, 123 filled at later taker trades. Fees were 2.45% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess +0.012% a day.

The thesis held in its direction, but by a small margin. To compare like with like, the same replay ran `kalshi-momentum`'s rule on the CPI markets alone, with no gasoline filter. Returns are on the dollars staked, with fees:

| Rule | Positions settled | Won | Return on each dollar | Yes side | No side |
| --- | --- | --- | --- | --- | --- |
| With the gasoline filter | 119 | 71.4% | +27.4% | +10.0% | +48.1% |
| No filter (CPI only) | 153 | 68.0% | +24.9% | +7.9% | +42.6% |

The filter dropped 34 of 153 positions, and the positions that it kept earned more on each dollar: +27.4% against +24.9%. So the filter is not refuted. But the gain is small for a filter that drops a fifth of the positions, and most of the gain over `kalshi-momentum` comes from dropping the payrolls and Fed markets, which that unit's result chose. As in `kalshi-momentum`, the falls earned much more than the rises: buying no after a fall earned +48.1% on each dollar, and buying yes after a rise +10.0%. A CPI-only rule on falls alone would be a new trial, fitted to this result.

## What it had to do without

- The nowcast itself. Gasoline is one input of the Cleveland Fed's nowcast. The nowcast also reads oil prices and earlier CPI readings, and it is the news that traders read. Its daily vintages would make a better filter.
- Trades alone, not the order book. The replay recorded 123 fills from 502 requests. The other 379 requests could include skipped repeats.
- A short sample with no crisis, and 119 positions.

## Literature

- Issue #1682: a review of Ottaviani and Sørensen (2015).
- Issue #1991: a review of Knotek and Zaman (2014).
