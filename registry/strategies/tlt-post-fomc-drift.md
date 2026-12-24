# Long-term Treasuries keep moving with their FOMC reaction

Draw `draw-1224131119`: an explore draw for an hourly strategy in the bonds market. `TLT` is one of the draw's suggested tickers. This thesis was written before any test.

## The claim

Long-term Treasuries go on moving in the direction of their own reaction to each scheduled FOMC statement. So a rule that holds `TLT` long for ten sessions after a rise in the statement's two hours, and short after a fall, earns more than three-month Treasury bills after costs.

## The mechanism

Brooks, Katz and Lustig (2018) report that Treasury yields drift for days after an FOMC decision, in the direction of the surprise. Their explanation is slow capital. Investors in bond funds see the decision and move their money over the next days and weeks. Dealers take the other side of these flows, but they can hold only so much risk, so the price moves again with each flow.

Hourly bars matter for the signal. The statement comes at 14:00 ET, and the press conference starts at 14:30. A daily return mixes the reaction with the morning's news. The two bars from 13:30 to 15:30 hold the statement and most of the press conference, and little else.

The loser is the fund investor who trades late, after the first move, and pays the price that the earlier flows have already moved.

## The sources

- Brooks, J., Katz, M. and Lustig, H. (2018, revised 2019). Post-FOMC announcement drift in U.S. bond markets. NBER Working Paper 25127. Their baseline sample ends on 2008-10-29, and the paper was published in 2018, as `metals-post-fomc-drift` records both dates. The paper has no review here yet: #1139 asks for one, and it asks whether a signed rule after the statement can be tested. This unattended run read no web page, so it rests on the summary in this repo.

## What the project already knows

- `fomc-post-window-tlt` held `TLT` long for 26 hours after every statement, whatever the reaction. It was rejected, and its write-up names the missing sign as its limit. This unit adds the sign, so it is a trial in the same family, `fomc-window-tlt`.
- `metals-post-fomc-drift` traded metal futures in the direction of the ten-year future for 48 hours after the statement. It was rejected on 19 meetings. It tested a step from bonds to metals. This unit tests the bonds themselves, on about 200 meetings.
- `haven-fx-cpi-payroll-drift` found no drift in the yen and the franc after CPI and payrolls.

## What the dependency graph says

The latest build has no usable edge into `TLT` (section 4 of [its report](../../docs/tickers/TLT.md)). The draw suggests no edge into `TLT` either. This rule reads only the fund's own bars and the FOMC calendar, so it uses no edge.

## The exact rule

- **Ticker:** `TLT`, on Alpha Vantage's hourly bars of the regular session, seven a day. The bars start at 09:30 ET and each hour after it.
- **Event:** `macro-calendar` / `fomc.statement`, with `scheduled` not 0.
- **Reaction:** the return over the bar that holds the statement and the bar after it, from the close at 13:30 to the close at 15:30 ET (`reaction: 2`).
- **Position:** long when the reaction is above 0, short when it is below 0, with the whole book. It enters at the 16:00 close on the statement's day and holds for 70 bars, ten sessions (`hold: 70`). Then it holds bills until the next statement.
- **Benchmark:** `cash`, because the rule is long and short.
- **Family:** `fomc-window-tlt`.

The paper gives neither value in the form that this rule needs. I chose ten sessions before the test: it is longer than the windows of 26 to 48 hours that failed, and it gives slow flows time to arrive. Meetings are about six weeks apart, so two windows never overlap. No other value is tried.

## The result expected, and what refutes it

**Expected:** a positive mean return over bills for each meeting, from both the long and the short side, with about eight round trips a year and small costs. The ten sessions hold much other news, so the t-statistic may be low.

**Refuted if** the mean excess return over bills is at or below zero, or if the harness rejects the unit. A gain from the long side alone would point to falling yields in the sample, not to drift. A gain only before 2008-10-29 would mean that the edge ended with the source's sample.
