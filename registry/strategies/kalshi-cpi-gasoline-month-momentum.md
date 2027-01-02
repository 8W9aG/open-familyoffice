# Follow a week's large move in Kalshi's CPI markets when the month's seasonally adjusted gasoline price moved the same way

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1211192507`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family.

`kalshi-cpi-gasoline-momentum` followed a week's 15c move in a Kalshi CPI market when the newest weekly change of the retail gasoline price had the same sign. It was rejected: Sharpe +1.10 and +8.2% a year against bills' +3.7%, but a deflated Sharpe ratio of 0.935 against the level of 0.95. Its filter raised the return on each dollar staked only from +24.9% to +27.4%. Two later trials replaced gasoline with the Cleveland Fed's nowcast (`kalshi-cpi-nowcast-momentum`, `kalshi-cpi-nowcast-gap`), and both earned less on each dollar than no filter.

This trial keeps gasoline, but it changes what the filter reads. The earlier filter read one week's change. But the CPI does not settle on one week. The BLS's motor fuel index for a month is the mean price over the calendar month. The headline month-on-month change that the BLS reports, which these markets settle on, is seasonally adjusted. So one week's change can have the opposite sign to the change that the CPI will show. For example, in a month where the price rose in the first week and fell a little in the second, the month's mean is still above the last month's mean. The earlier filter also skipped every market once the reference month had ended, because its newest weekly change was then more than 8 days old. Those are the last days before the release, when the whole month's gasoline price is known. This trial reads the change that the CPI measures: the month's mean price against the previous month's mean, less the usual change for that calendar month.

## In brief

- **Claim:** A week's 15c move in Kalshi's CPI prices continues when the month's seasonally adjusted gasoline price moved the same way.
- **Rule:** In a market's last 30 days, after a 15c move in a week, buy its side at up to 85c with 2% of the bankroll if the month's adjusted gasoline change agreed, and hold it.
- **Result:** Sharpe +1.12 and +8.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.3%; rejected.

## The claim

In Kalshi's CPI markets, a week's large move in the yes price continues when the reference month's seasonally adjusted change in the mean retail gasoline price, as known at the decision, has the same sign as the move. So buy the side that the move favours only then, and hold it to settlement. The return on the money staked, after Kalshi's taker fee, is above the bill rate, and above the return of the same move rule with no filter.

## The mechanism

Ottaviani and Sørensen (2015) show that in a binary market with heterogeneous beliefs, the price underreacts to news when each trader can invest only a bounded amount of money. So a move on news continues, and a move with no news, such as one large order in a thin market, has no reason to continue.

Gasoline is the largest source of month-to-month change in US headline CPI that is known before the release. A move that agrees with the change in gasoline that the CPI will measure is more probably a move on news than one that agrees only with the last week's change. The losers are the traders who sell into the move because they read last week's gasoline price, or no gasoline price, in place of the month's.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015.
- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. Headline and Core Inflation", Federal Reserve Bank of Cleveland Working Paper 14-03. The Cleveland Fed's nowcast reads weekly retail gasoline prices as an input of headline CPI. Its methodology page does not say how it makes a month's figure from the weeks.
- Bureau of Labor Statistics, "Measuring Price Change in the CPI: Motor fuel" (https://www.bls.gov/cpi/factsheets/motor-fuel.htm, modified 20 May 2026): "The CPI motor fuel index corresponds to average prices over a calendar month." It states no data sample.
- `kalshi-cpi-gasoline-momentum`'s write-up: the move rule, its parameters, its result, and the no-filter result on the CPI markets alone (+24.9% on each dollar).

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`, built on 2026-12-08) has `fred/GASREGW` as a member but has no Kalshi series, so no edge reaches the unit's markets. There is no `docs/tickers/` report for `KALSHI-CPI` or `GASREGW`. The thesis uses no edge from the graph.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. The market's id names its reference month, such as `KXCPI-25MAR` for March 2025.
- Signal: FRED's `GASREGW`, the weekly US regular retail gasoline price, as each value was known at each decision.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: as in `kalshi-momentum`. p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Gasoline: m is the mean of the `GASREGW` values known at the decision that are dated in the reference month, and m0 is the mean of the values dated in the month before it. The raw change is m / m0 − 1. The seasonal part is the mean of the same change, from the full month before to the full month, for the same calendar month in each of the `years` = 10 years before the reference month's year. The gasoline change is the raw change less the seasonal part. When no value in the reference month is known yet, or the month before has no value, the market is skipped. When fewer than `years` past years have the values, the seasonal part is the mean of those that do, and with none the market is skipped.
- Side: if p − p0 ≥ `move` = 0.15, p ≤ `cap` = 0.85 and the gasoline change > 0, buy yes. If p0 − p ≥ `move`, p ≥ 1 − `cap` = 0.15 and the gasoline change < 0, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: more positions than `kalshi-cpi-gasoline-momentum`'s 119, because markets in the days after the reference month ends are no longer skipped. The return on each dollar staked is above the +24.9% of the move rule with no filter on the CPI markets, and above that unit's +27.4%. The bankroll's return is above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The month filter is refuted if the positions that it keeps earn +24.9% or less on each dollar, the return with no filter.

## The test

`scripts/backtest.py kalshi-cpi-gasoline-month-momentum --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `CPI` and `KXCPI` markets, from July 2021 to 11 December 2026. These are the stored markets that the family's other CPI rules read. The gasoline price is FRED's `GASREGW`, as each value was known at each decision. The rule is `open_familyoffice/strategies/kalshi/kalshi_cpi_gasoline_month_momentum.py`, with its tests in `tests/test_kalshi_cpi_gasoline_month_momentum.py`. It ran with the parameters above and with no others. The family's other six trials ran again, so that each record counts seven trials. No verdict changed. The weekly gasoline filter's deflated Sharpe ratio falls from 0.918 to 0.896.

## The result

**Rejected.** The bankroll earned +11.7% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.97, its drawdown 4.3%, and its mean gross exposure 1.09% (`backtests/kalshi-cpi-gasoline-month-momentum.json`). StepM rejects a mean excess of zero at a family-wise error of 10%. But the deflated Sharpe ratio is 0.924 against the level of 0.95, over the family's seven trials, so the harness rejects it. Of 558 orders, 126 filled at later taker trades. Fees were 2.68% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess +0.021% a day.

The claim is refuted, because the harness rejects the rule. The month filter is not refuted. A separate replay of the same markets gives the table. As in the family's other write-ups, idle cash earns nothing in it. Returns are on the dollars staked, with fees.

| Positions | Settled | Won | Return on each dollar | Yes side | No side |
| --- | --- | --- | --- | --- | --- |
| This rule (month filter) | 122 | 73.0% | +57.8% | +65.2% | +48.9% |
| `kalshi-cpi-gasoline-momentum` (week filter) | 119 | 71.4% | +27.4% | +10.0% | +48.1% |
| No filter (CPI only) | 153 | 68.0% | +24.9% | +7.9% | +42.6% |
| No filter, markets that this rule also bought | 122 | 66.4% | +27.1% | +8.9% | +46.4% |
| No filter, markets that this rule did not buy | 31 | 74.2% | +14.4% | +3.0% | +25.2% |

- **One position makes almost half of the profit.** Yes on `KXCPI-26OCT-T0.3` cost $2,027 and paid $25,928. Its fill came on 14 October 2026, a day when taker trades bought yes at prices down to 5c, after a last price of 37c. Under the replay's fill rule, this fill is valid, but a fill of this kind will rarely happen again. The week filter bought the same market on a later day, for $14. Without this position, the rule's 121 other positions earned +33.4% on each dollar. That is still above the +24.9% with no filter and the +27.4% with the week filter.
- **The filter changed when a market is bought, more than which markets.** The month filter and the week filter bought 104 of the same markets. The no-filter rule bought the same 122 markets as this rule, but it earned +27.1% on them, because it bought them on earlier days. So much of the gain comes from the day of the purchase. This rule waits until the month's gasoline change agrees with the move.
- **The days after the month's end added little.** The week filter skipped those days. This rule bought 18 markets that the week filter did not buy, and they earned +26.5% on each dollar. The week filter bought 15 markets that this rule did not buy, and they earned +36.3%. The number of positions went up only from 119 to 122, not by as much as the thesis expected.
- **The months are many.** The 122 positions come from 49 reference months, and 36 of the months made money. The largest loss in a month was $2,492, on yes at a threshold of 0.2% for November 2025, the first CPI report after the government shutdown.

For the first time in this family, the yes side earned more than the no side. Without the October 2026 position, the yes side's return falls by a large amount, so this result is not dependable. Four filters that read CPI news have now been tried on one price rule. The two gasoline filters earned more on each dollar than no filter, and the two nowcast filters earned less.

## What it had to do without

- An official seasonal factor for gasoline. The rule takes the mean change of the same calendar month in the 10 years before. The BLS's own factors for motor fuel would be closer to the number that the CPI reports.
- The order book. Only trades are stored, so an order can fill only up to the size of later trades, at their prices. The replay recorded 126 fills from 558 requests. The other 432 requests could include skipped repeats. One fill at 5c, on a day of very low prices, makes almost half of the profit.
- A long sample. It has no crisis, and 122 positions in 49 months.

## Literature

- Issue #1682: a review of Ottaviani and Sørensen (2015).
- Issue #1991: a review of Knotek and Zaman (2014).
- The BLS motor fuel factsheet is a short methods page, not a paper, so no literature issue was opened for it.
