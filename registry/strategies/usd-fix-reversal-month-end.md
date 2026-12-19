# The dollar around the European fixes, on the month's last weekday only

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
