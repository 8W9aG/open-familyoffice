# Trade crude oil for the rest of the report day, by the sign of the stock change

Draw `draw-1218201413`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** USO keeps moving against the reported change in US crude stocks from an hour after EIA's weekly report to the close.
- **Rule:** On each report day, hold USO from 11:30 ET to the close, long after a fall in stocks and short after a rise, else bills.
- **Result:** −17.4% a year against bills' +1.7% from 2006 to 2026, Sharpe −1.85, with a drawdown of 98%; rejected.

## The claim

On the day of EIA's Weekly Petroleum Status Report, the United States Oil Fund (USO) keeps moving against the reported change in US commercial crude stocks after the first hour. It rises from 11:30 ET to the close after a fall in stocks (a draw), and falls after a rise (a build). A rule that holds USO long after a draw and short after a build, for those hours only, earns more than bills after costs.

## The mechanism

A draw says that physical crude is scarcer than the week before, and a build says the opposite. Ye and Karali (2016) find that an unexpected inventory change in the EIA report moves crude futures the other way at once, and that the response to the EIA report lasts longer and is larger than the response to the API report the evening before. If part of that response comes over hours, not minutes, a trader who reads the number at 10:30 and trades an hour later still earns some of it. The losers are the traders who take the other side late in the day: funds that rebalance to the close, and holders who sell into the news or buy against it.

This rule differs from the three units that tested the report before:

- `crude-eia-report-drift-hourly` and `crude-eia-report-fade-hourly` traded CL futures by the sign of the price's reaction to the report, not by the report's number. Both were rejected, but on Yahoo's 730 days of hourly bars, about 100 reports, so the test had little power.
- `crude-draw-uso-weekly` read the number, but held USO for a week that started about nine days after the report. It was rejected, before costs too. Its write-up said the response is within the day, and that the rule came too late.

This unit reads the number and holds only on the report's own day. USO's hourly bars from Alpha Vantage go back to 2006, and the report's archive in `macro-calendar` starts on 3 August 2011, so the test sees about 790 reports.

## The sources

- Ye, S. and Karali, B. (2016). *The informational content of inventory announcements: Intraday evidence from crude oil futures market.* Energy Economics 59, 349–364. doi:10.1016/j.eneco.2016.08.011. It was published in 2016. No page that the project has read states its sample end, so the spec gives the publication year only. Issue #1517 asks for a review of the paper, so no new literature issue is needed.

The paper measures the surprise against the analysts' consensus, which isn't free. This rule reads the raw change, so it tests the weaker claim that the sign of the change carries news that the price takes more than an hour to absorb. The raw change holds a seasonal part (stocks usually build in spring and fall in summer), which the market expects, so the signal is noisy.

## What the dependency graph says

USO has no research report. The report on CL, the future that USO holds (`docs/tickers/CL.md`, data through 2026-12-15), says: "the latest build has no usable edge". The draw suggested two edges into USO and DBE from the euro area's consumer prices, at a lag of five months. They are monthly, so they can't time an hour, and `uso-euro-inflation-easing` has tested the one into USO. This thesis uses no edge from the graph.

## The exact rule

- Ticker: USO, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`), which start each hour at 9:30 ET, 10:30 and so on to 15:30. The last bar ends at the close, 16:00.
- Signal: the `change` field of `macro-calendar`'s `wpsr.crude` (commercial crude excluding the SPR, thousand barrels, change from the week before), the last release visible when the rule acts. The score is `0 − change`, so it is positive after a draw.
- When: a release of `wpsr.release` falls within the last `hold: 5` hours of the decision, `after(wpsr.release, 5)`, which reads the half-open window (t − 5 h, t].
- Sizing: one ticker, with the side of the score: long after a draw, short after a build. Bills at every other hour.
- Timing: at the start t of each bar, the rule reads the bars closed by t, and fills at the close of the bar that starts at t (`docs/soundness.md`). A release at 10:30 ET on a Wednesday is in the window for the decisions at 10:30, 11:30, 12:30, 13:30 and 14:30, and not at 15:30. So the rule fills at 11:30, holds to the close at 16:00, and is flat overnight. It never sees the first hour after the release, which holds the immediate response. The report is sometimes on a Thursday at 12:00 ET after a holiday. Then the decision at 15:30 is in the window too, and the position is held overnight to the next day's 10:30. That happens a few times a year.
- Benchmark: cash, the three-month bill rate (DTB3), because the rule is in the market about 4.5 hours a week.
- Parameters are set here, before the test, and not tuned.

## The result expected, and what refutes it

Expected: a small positive mean return in the held hours, a few basis points a report, so that the rule earns a little more than bills. About 52 round trips a year at USO's spread take a large part of such a gain, so a rejection after costs is likely even if the drift is real.

Refuted if its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio decides the verdict label. If the return before costs is also at or below zero, the inventory number carries no news after the first hour, and the claim fails whatever the costs.

## The result

The test: `scripts/backtest.py crude-stocks-change-uso-session`, on Alpha Vantage's hourly bars of USO from 2011-08-03 to 2026-12-17 (27,060 hourly periods), with idle cash at the three-month bill rate. The rule read the report's numbers as `macro-calendar` holds them, each at its release time. It held USO for 789 reports, five bars each, so it was in the market 14.2% of the hours, as the rule intended.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The harness caught its planted look-ahead oracle.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −90.5% | |
| A year | −14.2% | +1.7% |
| Volatility | 10.2% | |
| Sharpe ratio | −1.66 | |
| Max drawdown | −91.0% | |

Costs came to 59% of capital, about 12 bp a round trip on the spread that the harness estimates from the bars' range. The harness reports that the return before costs isn't positive, so the costs are not the whole loss.

**Before costs.** I took each report's return from the fill at 11:30 ET to the close, from the same bars, with the rule's side. This is my own check, not the harness's. The mean was −10.1 bp a report (t = −2.07, 789 reports). After a draw, USO fell 15.1 bp on average in those hours (t = −2.38, 388 reports). After a build, it rose 5.4 bp (t = 0.72, 401 reports). So the price moved with the change in stocks after the first hour, not against it: a partial reversal of the first response, mostly after draws. It held in both halves: −13.4 bp a report from 2011 to 2016 and −8.4 bp from 2017.

**After the source.** Split at the paper's publication at the end of 2016, the Sharpe ratio was −1.71 before and −1.37 after. The edge did not appear after the source.

**The thesis did not hold.** The sign of the change in crude stocks did not predict a drift after the first hour; the price went the other way, which refutes the claim before costs as well as after them. This fits Ye and Karali's immediate response with some overshoot that partly reverses within the day. A rule that fades the number is a different trial, chosen after this result, so it would count as a second trial in a family with this unit. Its gross mean of about 10 bp a report is near the cost of a round trip, so it would likely fail after costs too.

## What it had to do without

- **The surprise.** The analysts' consensus of the change is not free, so the rule read the raw change, with its seasonal part.
- **The first hour.** Hourly bars start at 10:30 ET, the release time, and the rule fills at the bar's close at 11:30. The response that Ye and Karali find in the first minutes is not in the test.
- **Real spreads.** USO's costs come from the range estimate, as for the other hourly units.

Both are under `wanted` in the spec.

## Literature

Ye and Karali (2016) is already issue #1517, so no new literature issue was opened.

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2011-08-03 to 2026-12-18 | 2006-04-10 to 2026-12-24 |
| Return a year, net | -15.50% | -17.97% |
| Sharpe ratio, net | -1.805 | -1.909 |
| Maximum drawdown | -92.8% | -98.4% |
| Benchmark's return a year | +1.70% | +1.75% |
| Time in market | 14.2% | 14.2% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.

## Rerun with the values as first published (2026-12-27, #1502)

EIA's crude stocks counted the oil on producers' leases until October 2016, and then EIA took it out of the whole history. The first tests read the lower, restated values from the start. `wpsr.crude` now holds each week as its report printed it, and the restated value from the report of 13 October 2016. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -17.97% | -17.97% |
| Sharpe ratio, net | -1.909 | -1.909 |
| Maximum drawdown | -98.4% | -98.4% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

Neither the returns nor the verdict change. The rule reads the weekly change only, and the restatement didn't change its side on any report day of the test.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -17.97% | -17.38% |
| Sharpe ratio, net | -1.909 | -1.845 |
| Maximum drawdown | -98.4% | -98.1% |
| Costs, of capital | 59.0% | 57.8% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
