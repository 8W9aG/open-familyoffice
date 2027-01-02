# Long-term Treasuries keep moving with their FOMC reaction

Draw `draw-1224131119`: an explore draw for an hourly strategy in the bonds market. `TLT` is one of the draw's suggested tickers. This thesis was written before any test.

## In brief

- **Claim:** Long-term Treasuries go on moving in the direction of their own reaction to each FOMC statement.
- **Rule:** Hold TLT for ten sessions after each scheduled statement, long after a two-hour rise and short after a fall, else bills.
- **Result:** Sharpe +0.02 and +1.7% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 35%; rejected.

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

## The test

`uv run python scripts/backtest.py tlt-post-fomc-drift`, on hourly bars from 2002-08-13 to 2026-12-23 (42,812 periods). It is the eighth trial of the family `fomc-window-tlt`. The spec ran once to a record. An earlier start of the same spec was stopped for its slow speed, before it gave any result.

The returns are net of costs and before UK tax.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.078 over 8 trials, against the level of 0.95. StepM does not reject a zero alpha.

| | The rule, net | Bills |
| --- | --- | --- |
| Total return | +53.9% | +54.0% |
| Return a year | +1.8% | +1.8% |
| Volatility | 7.5% | 0.2% |
| Sharpe ratio over bills | +0.04 | |
| Largest drawdown | 34.9% | 0.0% |

- **Time in the market:** 31.6%, 13,543 bars.
- **The exposure test:** random exposure of the same size did better on 61% of draws (null p 0.613).
- **Costs** came to 14.0% of capital over 24 years, which is 19% of the Sharpe ratio before costs. So costs did not cause the failure.
- **Factors:** the alpha on the five factors and momentum is +0.5% a year, with a standard error of 1.5%.

**The meetings.** This table sums the excess over bills, net of costs, over each holding window in the record. I computed it after the test, and it chose nothing.

| Windows | Count | Mean (bps) | t-statistic | Positive |
| --- | --- | --- | --- | --- |
| All | 195 | +5.1 | +0.27 | 50.3% |
| Long, after a rise | 96 | +5.3 | +0.20 | 52.1% |
| Short, after a fall | 98 | +3.1 | +0.12 | 48.0% |
| To 2008-10-29 | 50 | +4.5 | +0.17 | 44.0% |
| After it | 145 | +5.3 | +0.23 | 52.4% |

One window of the 195 is in neither side's row, because the reaction before it came from two statements (see the last section).

**Other horizons.** A separate calculation from the stored closes gives the signed price move after 1, 2, 5 and 10 sessions, before costs, bills and dividends. The means are −1.9, +3.9, +15.1 and +9.7 basis points. Their t-statistics are −0.25, +0.40, +1.10 and +0.52. So no shorter hold shows a drift either. The five-session hold is the best of four looked at after the test, so it is not evidence.

## Did the thesis hold?

No. The harness rejects the unit, which refutes it. The mean excess is above zero, but by 5 basis points a meeting with a t-statistic of +0.27. The sign of the reaction told nothing about the next ten sessions: about half of the windows won.

**After the source.** The mean excess over bills after 2008-10-29 is above zero, so the `after the source` check passes. That is weak support, because the excess is as small as it was before that date.

The test's power is low. Ten sessions of `TLT` spread widely, so one standard error of the mean is about 19 basis points a meeting. A drift smaller than about 40 basis points would not show. So the result does not refute the paper, which measures yields after a policy surprise. It shows that the fund's own two-hour move is not a signal that pays.

**The family.** The other seven members were run again to count eight trials. Each stays rejected. Their deflated Sharpe ratios run from 0.017 to 0.437.

## What it had to do without

- **The policy surprise.** The rule reads the sign from the fund's own move, which also holds changes in the term premium. The move in short-rate futures around the statement would be cleaner. It is recorded under `wanted`.
- **Exact statement times.** `macro-calendar` gives 14:15 ET for every statement to 2012. A statement at another time in that span would have its reaction read at the wrong bars.
- **One meeting counted twice.** The calendar has scheduled events on two days in mid-September 2003, and their reactions had opposite signs. So the two positions cancelled for most of that window. The thesis said that no two windows overlap, and here they did.
- **The paper's text.** This run read no web page. The review may give a horizon or a maturity where the drift is stronger.

## Literature

No new issue was opened. #1139 already asks for the review of Brooks, Katz and Lustig (2018), and for whether a signed rule can be tested. This unit is one answer to that question.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +1.79% to +1.67%, and the daily Sharpe ratio over bills went from +0.037 to +0.022. The data also changed between the two runs, so the correction is not the only cause. The figures above, other than those in the summary, are from earlier runs.
