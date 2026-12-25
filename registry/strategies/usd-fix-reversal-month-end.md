# The dollar around the European fixes, on the month's last weekday only

## In brief

- **Claim:** On the month's last weekday, when fixing orders are largest, the dollar's rise before the ECB fix and fall after the London fix pays more than four fills cost.
- **Rule:** On the month's last weekday only, hold EURUSD and GBPUSD short from 08:00 to 14:00 Frankfurt time and long from 16:00 to 22:00 London time, else bills.
- **Result:** +0.8% a year against bills' +1.8% a year from 2003 to 2026, Sharpe -0.82, with a drawdown of 15%; rejected.

## The claim

The US dollar rises against the euro and the pound from the European open to the ECB fix, and falls from the London 4 p.m. fix to the end of the New York day. On the month's last weekday, when the fixing orders are largest, a rule that holds EURUSD and GBPUSD short (long the dollar) in the first window, long (short the dollar) in the second, and bills on every other hour, keeps more of that move after costs than `usd-fix-reversal-euro-pound` did, because it trades on one day a month, not on every day.

## What failed before, and what this revision changes

It is a `revise` draw (`draw-1219162051`) on hourly `fx`, a new trial in the family of `usd-european-fix-reversal` (#1217). Both earlier members hold the same two windows on every weekday, and both are rejected:

- `usd-european-fix-reversal` (USDCHF, USDCAD): on Dukascopy's hours from 2003, it lost all its capital by January 2007. Its costs took 730% of its Sharpe ratio before costs.
- `usd-fix-reversal-euro-pound` (EURUSD, GBPUSD): it lost all its capital by March 2007. Its costs took 932% of its Sharpe ratio before costs. On Yahoo's hours from 2024, the move before costs was about 0.5 bp a day, against about 4 to 5 bp a day of costs.

So the costs failed twice. Halving the spread didn't help, because four fills a day at about 1.3 bp each cost more than the move pays. That write-up said that the next revision "should cut the fills a day or trade a cheaper instrument, not change the pairs again". This revision cuts the fills. It changes one thing: the days. It keeps the pairs, the hours and the signs of the last member.

- **On the month's last weekday only.** That is about 4 fills a month, against about 88. The cost a month falls by about 95%.
- **The day with the largest fixing orders.** Index funds and equity hedgers rebalance at the London fix on the month's last trading day (Melvin and Prins, 2015; Evans, 2014; see `fx-month-end-equity-hedge`). Krohn, Mueller and Whelan explain the pattern by dealers who hedge the fixing orders that customers place. If the orders are largest at month-end, the dealers' hedging and the move should be largest then too. So the move a fill should be larger than on a usual day, not only the costs smaller.

The day was not chosen on a result: no backtest of these windows on month-end days has run.

## The mechanism

Krohn, Mueller and Whelan (2021) find a W-shaped intraday pattern in the dollar. Dealers buy dollars before the main benchmark fixes to hedge the fixing orders that customers place. That buying pushes the dollar up before the fix. After the fix, dealers unload the inventory, and the dollar reverts. The paper's order-flow results support inventory risk as the cause. The customers who trade at the fix pay for the dealers' inventory risk, and they lose to the rule. Month-end is when the most customers trade at the fix: funds that value their holdings at the WM/R 4 p.m. rate rebalance their currency hedges then.

## The sources

- Krohn, I., Mueller, P. and Whelan, P. (2021). Foreign Exchange Fixings and Returns Around the Clock. Bank of Canada Staff Working Paper 2021-48, October 2021. Its sample is "January 1999 until December 2019", as the parent's write-up records, so its sample end is 2019-12-31. This is the main source. The windows and quotes come from the family's write-ups. This run read no external page (an unattended run, #1528).
- Melvin, M. and Prins, J. (2015) and Evans, M. D. D. (2014), as `fx-month-end-equity-hedge` quotes them: rates move about ±15 bp between 15:45 and 16:00 London time on month-end days, and the moves reverse after the fix. 72% of the move in the hour before the month-end fix is reversed by noon the next day. These sources support "the fixing orders are largest at month-end". They don't give a fixed sign to the move: Melvin and Prins find that its sign comes from the month's equity returns.
- Serfaty (2026), `docs/literature/costs-first-locked-rules.md`: of 179 short-horizon rules, a month-end rule at the London fix in GBPUSD was one of four that passed the author's bar, and "always long on the last day earned most of the effect". So on month-end days the pound may rise into the fix. That is before the fix, outside this rule's windows, but it bears on the morning window.

## What the dependency graph says

Nothing that bears on the rule. The graph (`registry/graphs/all.json`) is built from daily closes, so its edges give lags in days. The rule acts on the hour of the day, on one day a month, so it uses no edge, and it neither agrees nor disagrees with one.

## The exact rule

- Tickers: `EURUSD` and `GBPUSD`, Dukascopy's hourly mid bars. A long position is short the dollar.
- Horizon: hourly.
- Day gate: `month_end(weekdays) <= $last`, with `last: 1`, so the bar's UTC date is the month's last weekday (Monday to Friday; an exchange holiday still counts). The windows fall between 06:00 and 21:00 UTC, so the bar's UTC date is the London date.
- Hour gate, as in the family: `(clock(Europe/Berlin) >= $pre_start and clock(Europe/Berlin) < $pre_end) or (clock(Europe/London) >= $post_start and clock(Europe/London) < $post_end)`, with `pre_start: 7`, `pre_end: 13`, `post_start: 15`, `post_end: 21`. So it holds from 08:00 to 14:00 Frankfurt time, and from 16:00 to 22:00 London time.
- Score: `difference(clock(Europe/Berlin), $mid)`, with `mid: 14`, as in `usd-fix-reversal-euro-pound`: below 0 in the first window (short the pairs), above 0 in the second (long the pairs).
- Sizing: equal shares, `side: sign`, half the book in each pair in the windows, else bills.
- Benchmark: cash (three-month bills).
- Costs: the pairs' quoted spreads, 1 bp each, IBKR's spot-FX commission, and their carry (`fxcarry`).

## The result expected, and what refutes it

Expected: the costs fall to about 4 fills a month, about 5 bp a month on half the book. If the move a month-end day is at least the everyday move, about 0.5 to 2.5 bp, and more if the month-end orders are larger, the net return is close to bills. It is held 12 hours a month, so its excess over bills is small, and a DSR of 0.95 over the family's three trials is unlikely. The most likely label is still rejected, but with a loss far smaller than the earlier members' ruin.

Refuted: a return before costs on month-end days that is not positive. That says the fixed-sign pattern doesn't hold on the days with the largest fixing orders, perhaps because the month-end flows have a sign of their own (Melvin and Prins). A net return below bills refutes the rule as a trade.

## The result

The test: `scripts/backtest.py usd-fix-reversal-month-end`, on Dukascopy's hourly `EURUSD` and `GBPUSD` mid bars from 2003-05-04 to 2026-12-18 (147,552 periods). Idle cash earned the three-month bill rate, a held pair earned or paid its carry (#1081), and fills paid half the spread and IBKR's spot-FX commission. The record is `backtests/usd-fix-reversal-month-end.json`.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's three trials. StepM doesn't reject a zero alpha. The Sharpe ratio over bills is −2.89.

| Metric | This revision, net | Bills |
| --- | --- | --- |
| Total | +1.7% | +52.5% |
| A year | +0.1% | +1.8% |
| Volatility | 0.6% | 0.0% |
| Sharpe ratio over bills | −2.89 | n/a |
| Max drawdown | −14.9% | 0.0% |
| Costs, share of capital | 36.6% | |

It held a position in 5.0% of the hours, with a mean gross exposure of 1.1%.

**The cut in fills worked. The thesis did not hold.**

- **The costs fell as planned.** The earlier members paid 99% and 104% of their capital in costs, and both lost all of it by 2007. This revision paid 36.6% over 23 years, and it never came near ruin: its worst drawdown is 15%. The fills a month fell from about 88 to about 4. The costs a fill are still higher than the 1.3 bp of the last member's Yahoo test, because the harness estimates the spread from each bar's range before 2024, when no quoted spread is on record.
- **The move before costs was not positive on month-end days.** The excess over bills, summed over the periods, is about −40% of capital. The costs are 36.6% of it. So before costs the rule earned about −4% over bills in 23 years, a little below zero. Both windows lost after costs: the morning window about −11% and the evening window about −12%, summed. The thesis said that a return before costs that is not positive refutes it. It does: on the days with the largest fixing orders, the euro and the pound did not move with the fixed-sign pattern. Melvin and Prins's finding, that the month-end move takes its sign from the month's equity returns, is one explanation. This test can't tell.

**After the source.** The source's sample ends on 2019-12-31. The 43,455 periods after it give the rule a Sharpe ratio of +3.00 against the bills' +19.82 (the bills barely vary, so their ratio is large), and a mean excess over bills that is not above 0. Both windows lost after the date too (about −3% each, summed, net). The edge didn't hold after the source.

**The family.** The family now counts three trials. `scripts/backtest.py usd-fix-reversal-month-end --family` reran `usd-european-fix-reversal` and `usd-fix-reversal-euro-pound`; their records are committed with this one.

## What it had to do without

- **The exact fix times.** Hourly bars can't hold to the ECB fix at 14:15 Frankfurt time, so the morning window ends at 14:00.
- **Quoted spreads before 2024.** Before 2024 the harness estimates the spread from each bar's range, which is higher than the 1 bp quoted for these pairs. So the costs here are likely too high, but the result doesn't rest on them: the move before costs was not positive.
- **A clean Friday exit.** When the month's last weekday is a Friday, the evening window ends at the market's weekly close, and the position was held over the weekend gap in 130 of the months. Those bars sum to about −1.6% of capital, a small part of the −40%. The result doesn't change without them.
- **A holiday calendar.** `month_end(weekdays)` counts an exchange holiday as a weekday, so a month that ends on a holiday trades that day, not the last trading day.

## Datasets wanted

None. Dukascopy's hourly bars from 2003 cover the paper's sample. A dataset of the month's fixing volumes would let a rule take the side of the flow, but no such dataset is known to be free.

## Literature issues opened

None. Issue #1740 already asks for a review of Krohn, Mueller and Whelan (2021). Melvin and Prins (2015) and Evans (2014) are cited in `fx-month-end-equity-hedge`, and Serfaty (2026) has its page in `docs/literature/costs-first-locked-rules.md`.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,552 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.1% | +0.4% |
| Sharpe ratio, net | -2.89 | -2.46 |
| Maximum drawdown | -14.9% | -11.5% |
| Costs, of capital | 36.6% | 31.0% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.4% | +0.8% |
| Sharpe ratio, net | -2.46 | -0.82 |
| Maximum drawdown | -11.5% | -15.5% |
| Costs, of capital | 31.0% | 25.4% |
| Mean gross exposure | 1.0% | 2.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.
