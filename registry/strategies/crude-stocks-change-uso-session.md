# Trade crude oil for the rest of the report day, by the sign of the stock change

Draw `draw-1218201413`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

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
