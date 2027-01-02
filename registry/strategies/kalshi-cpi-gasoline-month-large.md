# Follow a week's large move in Kalshi's CPI markets only when the month's gasoline change can move the printed CPI

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1223034523`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-month-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family, which has ten trials before it.

`kalshi-cpi-gasoline-month-momentum` followed a week's 15c move in a Kalshi CPI market when the reference month's seasonally adjusted change in the mean retail gasoline price had the same sign. It was rejected. Its record now gives Sharpe +1.15 and +8.5% a year against bills' +3.7%, but a deflated Sharpe ratio of 0.830 against the level of 0.95. `kalshi-cpi-gasoline-month-fall`'s write-up replayed the rule with the current harness. The filter raised the return on each dollar only from +30.4% to +32.4% on the no side, and from +2.3% to +20.1% on the yes side.

One weakness of the filter is that it reads only the sign. An adjusted change of +0.1% passes it in the same way as a change of +8%. But the CPI is printed to 0.1 of a percentage point, and a very small gasoline change cannot move that number. For such a month, the sign of the change is close to a coin toss, and the filter lets about half of the moves with no news through. This trial keeps the rule and its parameters, and adds one condition: the gasoline change must be large enough to move the printed CPI by half of its smallest step.

## In brief

- **Claim:** A week's 15c move in Kalshi's CPI prices continues when the month's gasoline change is large enough to move the printed CPI the same way.
- **Rule:** In a market's last 30 days, after a 15c move, buy its side at up to 85c with 2% of the bankroll if adjusted gasoline moved 1.5% that way, and hold it.
- **Result:** Sharpe +1.11 and +8.2% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.3%; rejected.

## The claim

In Kalshi's CPI markets, a week's 15c move continues when the reference month's seasonally adjusted gasoline change, as known at the decision, has the move's sign and is at least 1.5% in size. Buying the side that the move favours only then, as a taker, earns more than the bill rate after Kalshi's fee. The return on each dollar staked is above that of the rule that reads only the sign.

## The mechanism

Ottaviani and Sørensen (2015) show that a binary market's price underreacts to news when each trader can invest only a bounded amount. So a move on news continues, and a move with no news has no reason to continue. The filter's work is to tell the two apart.

Gasoline has a weight of about 3% to 4% in the CPI (`kalshi-cpi-gasoline-momentum`'s thesis). At 3.5%, an adjusted gasoline change of 1.5% moves the headline CPI by about 0.05 of a percentage point. That is half of the 0.1-point step between two printed values, and between two of Kalshi's thresholds. A smaller change will usually leave the printed number where it was, so it is not news about the payout. The losers are the traders who sell into a move that the month's gasoline price already explains.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. Literature issue #1682.
- The write-ups of `kalshi-cpi-gasoline-momentum`, `kalshi-cpi-gasoline-month-momentum` and `kalshi-cpi-gasoline-month-fall`: the move rule, the gasoline filter, the CPI weight and the results above.

This run is unattended and read no web pages. The weight of 3% to 4% is the family's earlier figure, not a value read again from the Bureau of Labor Statistics.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has `fred/GASREGW` as a member but has no Kalshi series, so no edge reaches the unit's markets. There is no `docs/tickers/` report for `KALSHI-CPI` or `GASREGW`. The thesis uses no edge from the graph.

## The exact rule

The rule is that of `kalshi-cpi-gasoline-month-momentum`, with one more condition.

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. The market's id names its reference month.
- Signal: FRED's `GASREGW`, the weekly US regular retail gasoline price, as each value was known at each decision.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Gasoline: g is the mean of the `GASREGW` values known at the decision that are dated in the reference month, over the mean of the month before, less 1, less the mean of the same change for the same calendar month in each of the `years` = 10 years before.
- Side: if p − p0 ≥ `move` = 0.15, p ≤ `cap` = 0.85 and g ≥ `min_change` = 0.015, buy yes. If p0 − p ≥ `move`, p ≥ 1 − `cap` = 0.15 and g ≤ −`min_change`, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day and before the next CPI release. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

`min_change` comes from the CPI weight and the printed step, not from a test. No other value will be tried.

## The result expected, and what refutes it

Expected: fewer positions than the revised unit's 125, by about a quarter to a half. A higher return on each dollar staked than its +29.5%. A return a year near or below its +8.5%, because less money is at risk.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The size condition is refuted if the positions that it keeps earn no more on each dollar than the positions that it removes from the revised unit.

## The test

`scripts/backtest.py kalshi-cpi-gasoline-month-large --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `CPI` and `KXCPI` markets, from 2 July 2021 to 23 December 2026. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_cpi_gasoline_month_large.py`. It calls the `step` of `kalshi-cpi-gasoline-month-momentum` and keeps only its orders with a gasoline change of 1.5% or more. Its tests are in `tests/test_kalshi_cpi_gasoline_month_large.py`. It ran with the parameters above and with no others. The family's other ten trials ran again, so that each record counts 11 trials. No verdict changed.

## The result

**Rejected.** The bankroll earned +8.3% a year, against bills' +3.7% a year. Its Sharpe ratio was +1.14 and its drawdown 4.3% (`backtests/kalshi-cpi-gasoline-month-large.json`). StepM rejects a mean excess of zero at a family-wise error of 10%. But the deflated Sharpe ratio is 0.794 against the level of 0.95, over the family's 11 trials, so the harness rejects it. Of 483 orders, 108 filled at later taker trades. Fees were 2.31% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess +0.012% a day.

The claim is refuted, because the harness rejects the rule. The size condition is not refuted by the thesis's test, but the evidence for it is weak. A separate replay of the same markets gives the table. This rule's replay matches its record on each day. Returns are the net payoffs over the money staked, with fees, on the settled positions. Each rule buys both sides in one run.

| Positions | Filled | Settled | Won | Return on each dollar | Without the largest gain |
| --- | --- | --- | --- | --- | --- |
| This rule (change of 1.5% or more) | 108 | 104 | 74.0% | +32.5% | +28.9% |
| This rule, yes side | 59 | 59 | 66.1% | +23.9% | +18.9% |
| This rule, no side | 49 | 45 | 84.4% | +43.0% | +35.3% |
| `kalshi-cpi-gasoline-month-momentum` (sign only) | 125 | 121 | 72.7% | +31.4% | +28.1% |
| Its positions in markets that this rule did not buy | 17 | 17 | 64.7% | +15.7% | −19.1% |
| No filter (CPI only) | 156 | 152 | 67.1% | +22.3% | +19.4% |

- **The condition removed the weaker positions, but there were few of them.** It removed 17 of 125 positions, or 14%. The thesis expected a quarter to a half. The removed positions earned +15.7% on each dollar, about half of the +32.5% of those that it kept. One no position in `KXCPI-25JUL-T0.2` made more than their whole profit. Without it they lost 19.1%.
- **The removed positions were small.** They took 6% of the money that the revised unit staked. So the return on each dollar went up only from +31.4% to +32.5%, and the Sharpe ratio did not change at +1.14.
- **The sign filter was not letting much noise through.** When a CPI market moves 15c in a week and gasoline's sign agrees, the gasoline change is usually already 1.5% or more. So the weakness that this trial set out to fix was a small one.
- **The deflated Sharpe ratio did not go up.** On the same 11 trials, this rule has 0.794 and the revised unit 0.802. This rule bought in 39 reference months, against 49, and 29 of them made money. Its largest loss in a month was $2,839, for November 2025, the first CPI report after the government shutdown.

Three changes to the gasoline month rule have now been tested: a maker's bid, the no side alone, and this size condition. None raised its Sharpe ratio. Its limit is the number of independent CPI reports, 49 months with a position, and not how the filter reads gasoline. More trials on the same months raise the level that each must pass, so a further revision should add new months or new markets, not a new filter.

## What it had to do without

- The order book. Only trades are stored, so an order can fill only up to the size of later trades, at their prices. 375 of 483 orders found no later taker trade on their side within a day, or before the next release.
- The CPI weight of motor fuel in each month. The rule uses one weight, 3.5%, for the whole sample.
- An official seasonal factor for gasoline. The rule takes the mean change of the same calendar month in the 10 years before.
- A long sample. It has no crisis, and 104 settled positions.

## Literature

- Issue #1682: a review of Ottaviani and Sørensen (2015).
- No new source was cited, so no literature issue was opened.
