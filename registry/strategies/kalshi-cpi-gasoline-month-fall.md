# Buy no after a week's large fall in Kalshi's CPI markets when the month's seasonally adjusted gasoline price fell

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1219035822`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-month-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family, which has nine trials before it.

`kalshi-cpi-gasoline-month-momentum` followed a week's 15c move in a Kalshi CPI market when the reference month's seasonally adjusted change in the mean retail gasoline price had the same sign. It was rejected: Sharpe +0.97 and +11.7% a year against bills' +3.7%, with a deflated Sharpe ratio of 0.924 against the level of 0.95. Its yes side earned +65.2% on each dollar staked, but one yes fill at 5c, after a last price of 37c, made almost half of the rule's profit. Without that fill, the yes side's return falls by a large amount. Its no side earned +48.9% on each dollar, with no such single position. `kalshi-cpi-gasoline-month-maker` removed the lucky fill with a maker's bid, and its yes side then earned +0.2% on each dollar.

The family's write-ups show the same split in every CPI trial. With no filter, the no side earned +42.6% on each dollar and the yes side +7.9%. With the weekly gasoline filter, +48.1% and +10.0%. With the nowcast filter, +44.8% and +1.4%. So this trial keeps only the no side: it buys no after a fall that the month's gasoline change agrees with, and it does not buy yes after a rise.

**This split was found after the tests.** `kalshi-cpi-nowcast-momentum`'s write-up said that "a rule on falls alone would be fitted to these results". That is true, and this trial is that rule. It is counted as a trial in the family, so the deflated Sharpe ratio counts all ten trials. The test here is whether the no side alone clears the harness when the lucky yes fill is no longer there to help. Its result before the earlier tests is not out of sample, and the thesis does not claim it is.

## In brief

- **Claim:** A week's 15c fall in a Kalshi CPI market continues when the month's seasonally adjusted gasoline price fell too.
- **Rule:** In a market's last 30 days, after a 15c fall in a week, buy no at up to 85c with 2% of the bankroll if the month's adjusted gasoline change fell, and hold it.
- **Result:** Sharpe +0.84 and +6.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.0%; rejected.

## The claim

In Kalshi's CPI markets, after a week's fall of 15c or more in the yes price, buying no as a taker, when the reference month's seasonally adjusted gasoline change as known then is down, earns more than the bill rate after Kalshi's fee. The return on each dollar staked is above the +42.6% of the no side of the move rule with no filter.

## The mechanism

Two parts.

- **Underreaction.** Ottaviani and Sørensen (2015) show that a binary market's price underreacts to news when each trader can invest only a bounded amount. So a fall on news continues. Gasoline is the largest part of the month's change in headline CPI that is known before the release, and the CPI's motor fuel index is the mean price over the calendar month. A fall that the month's adjusted gasoline change agrees with is more probably a fall on news.
- **YES optimism.** Bartlett and O'Hara (2026) find that Kalshi's takers "systematically overbet YES". In broad-based markets such as CPI, takers buy yes on 53.2% of trades but only 38.4% of the markets settle yes (as quoted in `kalshi-macro-yes-optimism-fade`'s thesis). After a fall, the takers who buy yes back are the optimists. They slow the fall's continuation on the no side, and they help the continuation of a rise on the yes side. So the no side should keep more of the underreaction than the yes side. In `kalshi-macro-yes-optimism-fade`, buying no at mid prices in CPI markets earned +29.6% on each dollar.

The losers are the yes takers who buy against a fall that the month's gasoline price supports.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. This is the main source. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. Literature issue #1682.
- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper. Its data run to 11 March 2026, and its first version is dated 16 April 2026, as `kalshi-macro-yes-optimism-fade`'s thesis records. This run did not read it again: it is unattended and reads no web pages. Literature issue #1782.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", reviewed in `docs/literature/kalshi-makers-takers.md`. Takers lose much more than makers, and Kalshi's prices show a favourite–longshot bias.
- The family's write-ups: the move rule, the gasoline month filter, and the results by side that this trial is fitted to.

The spec's `source` stays Ottaviani and Sørensen (2015), published in 2015, as in the revised unit. The whole sample is after that date.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has `fred/GASREGW` as a member but has no Kalshi series, so no edge reaches the unit's markets. There is no `docs/tickers/` report for `KALSHI-CPI` or `GASREGW`. The thesis uses no edge from the graph.

## The exact rule

The rule is that of `kalshi-cpi-gasoline-month-momentum`, with the yes side removed.

- Series: Kalshi's `KXCPI` (US CPI, month on month), with its earlier series `CPI`. The market's id names its reference month.
- Signal: FRED's `GASREGW`, the weekly US regular retail gasoline price, as each value was known at each decision.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped.
- Gasoline: the mean of the `GASREGW` values known at the decision that are dated in the reference month, over the mean of the month before, less 1, less the mean of the same change for the same calendar month in each of the `years` = 10 years before.
- Side: if p0 − p ≥ `move` = 0.15, p ≥ 1 − `cap` = 0.15 and the gasoline change < 0, buy no. Else buy nothing. A rise never buys yes.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought no, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: about half of the revised unit's 122 positions. A return on each dollar staked near the revised unit's no side, +48.9%. A lower return a year than the revised unit's +11.7%, because the rule stakes less and has no yes fill at 5c. But a Sharpe ratio near or above its +0.97, because the yes side's losses and its one large gain are both gone.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The no side's edge is refuted if the positions earn +42.6% or less on each dollar, the no side's return with no filter.

## The test

`scripts/backtest.py kalshi-cpi-gasoline-month-fall --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `CPI` and `KXCPI` markets, from 2 July 2021 to 19 December 2026. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_cpi_gasoline_month_fall.py`. It calls the `step` of `kalshi-cpi-gasoline-month-momentum` and keeps only its orders for no. Its tests are in `tests/test_kalshi_cpi_gasoline_month_fall.py`. It ran with the parameters above and with no others. The family's other nine trials ran again, so that each record counts ten trials. No verdict changed.

## The result

**Rejected.** The bankroll earned +6.5% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.88 and its drawdown 2.0% (`backtests/kalshi-cpi-gasoline-month-fall.json`). The deflated Sharpe ratio is 0.619 against the level of 0.95, over the family's ten trials, and StepM does not reject a mean excess of zero. Of 254 orders, 55 filled at later taker trades. Fees were 1.21% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess +0.007% a day.

The claim is refuted, because the harness rejects the rule. The no side's edge is also refuted by the threshold that the thesis set, but that threshold came from an older harness, as the next paragraph says.

**The revised unit's numbers had changed before this test.** The thesis took its numbers from the revised unit's write-up. Since then, the replay cancels a taker's order at the next scheduled release (#2852). The CPI release at 12:30 UTC on 14 October 2026 came before the trades at 5c and 7c in `KXCPI-26OCT-T0.3`. So the fill that made almost half of the revised unit's profit no longer happens, and that unit's record now gives +8.5% a year, a Sharpe ratio of +1.15 and a deflated Sharpe ratio of 0.830, not the +11.7% and +0.97 in its summary. Its verdict did not change. So the yes side no longer depends on one lucky fill, and the premise of this trial is weaker than the thesis said.

A separate replay of the same markets with the current harness gives the table. Idle cash earns nothing in it. Returns are the net payoffs over the money staked, with fees. The 4 positions of this rule that are still open count as no gain.

| Positions | Filled | Settled | Won | Return on each dollar | Without the largest gain |
| --- | --- | --- | --- | --- | --- |
| This rule (month filter, no side) | 55 | 51 | 82.4% | +32.4% | +25.2% |
| Month filter, yes side | 72 | 72 | 65.3% | +20.1% | +15.3% |
| `kalshi-cpi-gasoline-month-momentum` (both sides) | 125 | 121 | 72.7% | +29.5% | +25.9% |
| No filter, no side (CPI only) | 103 | 99 | 66.7% | +30.4% | +25.7% |
| No filter, yes side (CPI only) | 99 | 98 | 62.2% | +2.3% | −1.0% |

- **The no side still earned more than the yes side,** with no filter (+30.4% against +2.3%) and with the month filter (+32.4% against +20.1%). So the split between the sides is still there with the current harness. It is smaller than the old numbers said.
- **The month filter adds little to the no side.** It raised the return on each dollar from +30.4% to +32.4%, and won more often (82.4% against 66.7%). But without its largest gain, a no position with a net gain of $3,480, the rule earned +25.2%, against +25.7% with no filter. The filter's gain is in the yes side, where it raised the return from +2.3% to +20.1%.
- **The yes side helps the bankroll.** Removing it halved the money at risk, and it removed positions that earned more than bills. So the return a year fell from +8.5% to +6.5% and the Sharpe ratio from +1.15 to +0.88. The thesis expected a Sharpe ratio near or above the revised unit's. That did not happen.
- **The sample is small.** 51 settled positions in five years. 82.4% won, but the largest gain is a fifth of the profit.

Ten changes to one price rule have now been tested in this family. On Kalshi's CPI markets, the month's gasoline change is the most useful filter that the family has found, but the harness rejects each rule that uses it. A rule with only one side does not fix that.

## What it had to do without

- The order book. Only trades are stored, so an order can fill only up to the size of later trades, at their prices. 199 of 254 orders found no later taker trade on their side within a day, or before the next release.
- An official seasonal factor for gasoline. The rule takes the mean change of the same calendar month in the 10 years before.
- A long sample. It has no crisis, and 51 settled positions.
- The text of Bartlett and O'Hara (2026), which this unattended run did not read. Its numbers are those that `kalshi-macro-yes-optimism-fade`'s thesis quotes.

## Literature

- Issue #1682: a review of Ottaviani and Sørensen (2015).
- Issue #1782: a review of Bartlett and O'Hara (2026).
- `docs/literature/kalshi-makers-takers.md` covers Bürgi, Deng and Whelan (2025). No new source was cited, so no literature issue was opened.
