# Hold crude oil for the week after an inventory draw

Draw `draw-1203011023`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** USO earns more in the week after a fall in US crude stocks than after a rise.
- **Rule:** Each week, hold USO after a draw in US commercial crude stocks in the last EIA report, else bills.
- **Result:** Sharpe -0.36 against USO's -0.04 from 2006 to 2026, with a drawdown of 91% against 98%; rejected.

## The claim

The week after EIA's Weekly Petroleum Status Report shows a fall in US commercial crude stocks (a draw), USO earns more than in the week after it shows a rise (a build). A rule that holds USO only after a draw, and holds bills after a build, beats buy-and-hold of USO after costs.

## The mechanism

A draw tells the market that physical oil is scarcer than the week before. Ye and Karali (2016) find that an unexpected inventory change moves crude futures the other way at once, and that the response to EIA's report lasts longer and is larger than the response to the API's. If the market takes more than the day of the report to absorb the news, or if draws persist from week to week (refineries run hard for weeks, imports move slowly), then the price keeps rising after a draw. The losers are the traders who react to the report late, and the holders who sell into a tightening market.

`crude-roll-yield-filter` wanted these inventories and read the curve's slope in their place, because the registry had no EIA data then. `macro-calendar` now holds the report's numbers at their release time (#1397). No strategy reads them yet.

## The sources

- Ye, S. and Karali, B. (2016). *The informational content of inventory announcements: Intraday evidence from crude oil futures market.* Energy Economics 59, 349–364. Its abstract: "unexpected inventory changes in both API and EIA reports exert an immediate inverse impact on returns and a positive impact on volatility; but the duration and magnitude of EIA inventory shocks are longer and larger". It was published in 2016. No page that could be read states its sample end, so the spec gives the publication year only.

The paper measures the surprise against the analysts' consensus, which isn't free. This rule reads the raw change, so it tests the weaker claim that the sign of the change itself carries news a week later.

## The exact rule

- Ticker: USO.
- Signal: the `change` field of `macro-calendar`'s `wpsr.crude` (commercial crude excluding the SPR, thousand barrels, change from the week before), the last release visible when the rule acts.
- When: the change is below `zero: 0` (a draw).
- Sizing: hold USO fully when the condition holds, else bills. Rebalance weekly, on Yahoo's weekly bars.
- Timing: the rule acts at the start of a week and reads the report of the week before (usually its Wednesday). It fills at that week's close and holds to the next week's close. So the position starts about nine days after the report it reads, and a newer report comes out while it is held. The test is of persistence, not of the response on the day.
- Benchmark: USO bought and held.
- Parameters are set here, before the test, and not tuned.

## The result expected, and what refutes it

Expected: the rule is in USO about half the weeks, with a mean weekly return after a draw above the mean after a build, so it beats USO with less volatility.

Refuted if its mean excess return over USO after costs is at or below zero, or if its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio decides the verdict label. The report's archive starts on 3 August 2011, so the rule holds only bills before then.

## The result

The test: `scripts/backtest.py crude-draw-uso-weekly`, on Yahoo's daily prices of USO from 2011-08-09 to 2026-12-02 (3,852 periods), rebalanced weekly, with idle cash at the three-month bill rate and UK tax. The rule reads the report's numbers as `macro-calendar` holds them, each at its release time.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.126 against the level 0.95, over 1 trial. StepM does not reject a zero alpha.

| Metric | Strategy, net | USO bought and held |
| --- | --- | --- |
| Total | −75.9% | −42.4% |
| A year | −8.9% | −3.5% |
| Volatility | 22.9% | 37.0% |
| Sharpe ratio | −0.36 | +0.05 |
| Max drawdown | −81.0% | −94.9% |

It was in USO 49.5% of the time, so about half the reports showed a draw. Its beta to USO is 0.38. Costs came to 45.7% of capital: the signal flips often, so the rule enters and leaves USO many times a year, and pays USO's estimated spread each time. The harness reports that its return before costs isn't positive, so the costs are not the whole loss.

**The thesis did not hold.** A draw in the last report did not predict a better week for USO than a build. The rule was out of USO in about half the weeks, which cut its volatility and its worst drawdown, but it lost more than USO bought and held, before costs as well as after them. This fits an efficient response on the day: Ye and Karali find the response within the day, and the rule enters about nine days after the report it reads, with a newer report out in the meantime.

**After the source.** The split is at the publication, 2016-12-31. Before it the rule's Sharpe ratio is −1.18 against USO's −0.42. After it the rule's is +0.09 against USO's +0.31, and its mean excess over USO is below zero (−0.041% a period). So the edge didn't hold after the source either.

## What it did without

- **The surprise.** The paper measures the change against the analysts' consensus, which isn't free. The raw change mixes the expected part, such as the seasonal builds in spring and draws in summer, with the news.
- **Speed.** A weekly rule acts on the start of the week after the report, so it misses the response on the day. A daily or hourly rule that holds from the report's release could test the paper's own window, but the paper finds that window short.
- **The curve.** USO holds front-month futures and pays the roll. A draw goes with backwardation, which a fund of later months would earn differently.
- **A quoted spread.** No page states USO's spread, so the harness estimates it from daily ranges (#1175). That estimate is mostly the bar's volatility, so the costs may be overstated.

## Literature issues opened

- Issue #1517: Ye and Karali (2016), the informational content of inventory announcements.

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2011-08-09 to 2026-12-15 | 2006-04-18 to 2026-12-24 |
| Return a year, net | -9.06% | -10.15% |
| Sharpe ratio, net | -0.381 | -0.420 |
| Maximum drawdown | -81.3% | -91.2% |
| Benchmark's return a year | -4.36% | -6.60% |
| Benchmark's Sharpe ratio | +0.022 | -0.041 |
| Time in market | 49.3% | 48.7% |
| Deflated Sharpe ratio | 0.022 | 0.005 |

The verdict does not change.

## Rerun with the values as first published (2026-12-27, #1502)

EIA's crude stocks counted the oil on producers' leases until October 2016, and then EIA took it out of the whole history. The first tests read the lower, restated values from the start. `wpsr.crude` now holds each week as its report printed it, and the restated value from the report of 13 October 2016. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -10.15% | -9.83% |
| Sharpe ratio, net | -0.420 | -0.411 |
| Maximum drawdown | -91.2% | -90.5% |
| Deflated Sharpe ratio | 0.005 | 0.008 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -9.83% | -8.85% |
| Sharpe ratio, net | -0.411 | -0.363 |
| Maximum drawdown | -90.5% | -90.5% |
| Costs, of capital | 51.6% | 48.6% |
| Deflated Sharpe ratio | 0.008 | 0.016 |

The verdict does not change.
