# Buy no after a week's large fall in Kalshi's CPI markets when the month's seasonally adjusted gasoline price fell

Draw `draw-1219035822`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-cpi-gasoline-month-momentum`. This thesis was written before any test. It is a new trial in the `kalshi-momentum` family, which has nine trials before it.

`kalshi-cpi-gasoline-month-momentum` followed a week's 15c move in a Kalshi CPI market when the reference month's seasonally adjusted change in the mean retail gasoline price had the same sign. It was rejected: Sharpe +0.97 and +11.7% a year against bills' +3.7%, with a deflated Sharpe ratio of 0.924 against the level of 0.95. Its yes side earned +65.2% on each dollar staked, but one yes fill at 5c, after a last price of 37c, made almost half of the rule's profit. Without that fill, the yes side's return falls by a large amount. Its no side earned +48.9% on each dollar, with no such single position. `kalshi-cpi-gasoline-month-maker` removed the lucky fill with a maker's bid, and its yes side then earned +0.2% on each dollar.

The family's write-ups show the same split in every CPI trial. With no filter, the no side earned +42.6% on each dollar and the yes side +7.9%. With the weekly gasoline filter, +48.1% and +10.0%. With the nowcast filter, +44.8% and +1.4%. So this trial keeps only the no side: it buys no after a fall that the month's gasoline change agrees with, and it does not buy yes after a rise.

**This split was found after the tests.** `kalshi-cpi-nowcast-momentum`'s write-up said that "a rule on falls alone would be fitted to these results". That is true, and this trial is that rule. It is counted as a trial in the family, so the deflated Sharpe ratio counts all ten trials. The test here is whether the no side alone clears the harness when the lucky yes fill is no longer there to help. Its result before the earlier tests is not out of sample, and the thesis does not claim it is.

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
