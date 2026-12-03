# Hold crude oil for the week after an inventory draw

Draw `draw-1203011023`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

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
