# Follow crude oil's reaction to the weekly EIA report for the rest of the session

Draw `draw-1203131216`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## The claim

On the day of EIA's Weekly Petroleum Status Report, the move of WTI crude futures (CL) over the hours that span the release continues for the rest of the US afternoon. A rule that holds CL long after a rise and short after a fall, from noon to 16:00 ET on report days only, earns more than bills after costs.

## The mechanism

The report is the main scheduled news on US oil supply each week. Ye and Karali (2016) find that an unexpected change in inventories moves crude futures the other way at once, and that the response to EIA's report lasts longer and is larger than the response to the API's report the evening before. If part of the response comes after the first minutes, the move continues: slow traders, such as funds that rebalance on the day's trend, and hedgers who act later in the day, buy after a draw and sell after a build. The losers are those who trade against the news late in the day, and liquidity providers who take the other side of that order flow.

The rule reads the price's own reaction, not the inventory number. The surprise against the analysts' consensus is what moves the price, and the consensus isn't free. The sign of the reaction is the market's own reading of the surprise. `crude-draw-uso-weekly` read the raw change in stocks and held for a week; it was rejected, which fits a response within the day. This rule tests the hours of that day.

## The sources

- Ye, S. and Karali, B. (2016). *The informational content of inventory announcements: Intraday evidence from crude oil futures market.* Energy Economics 59, 349–364. Its abstract: "unexpected inventory changes in both API and EIA reports exert an immediate inverse impact on returns and a positive impact on volatility; but the duration and magnitude of EIA inventory shocks are longer and larger". It was published in 2016. No page that could be read states its sample end, so the spec gives the publication year only. Issue #1517 is to review it.
- Gao, Han, Li and Zhou (2018), market intraday momentum: the return early in the day predicts the return of the last half hour, more so on days with news (`spy-intraday-momentum`). This rule asks the same of the hours after one scheduled release in one commodity.

## The exact rule

- Ticker: CL, Yahoo's continuous front-month WTI futures (`CL=F`), on hourly bars, which start on the hour.
- Event: `macro-calendar`'s `wpsr.release`, each release at its time in ET, usually Wednesday at 10:30.
- When: a release is within the last `hold: 4` hours of the time at which the rule acts (`after`, hours `hold`). For a 10:30 release, the rule acts at 11:00, 12:00, 13:00 and 14:00 ET.
- Score: CL's return over the last `window: 4` hourly bars. With `window` equal to `hold`, each of these windows holds the bar of the release. At 11:00 it is the move from 07:00 to 11:00, and at 14:00 the move from 10:00 to 14:00.
- Sizing: one ticker, side `sign`: long CL when the score is above zero, short when it is below. Bills at every other hour.
- Timing: the harness fills each order at the close of the bar that starts when the rule acts, and holds it to the close of the next bar. So the rule holds CL from 12:00 to 16:00 ET on a report day, and the first hour after the release is not traded.
- Benchmark: cash (three-month bills), as the rule is long or short.
- `hold` and `window` are set here, before the test, and not tuned.

## The result expected, and what refutes it

Expected: about 100 report days in Yahoo's two years of hourly bars, four hours each, so CL is held about 2% of the time. The mean return of those hours, signed by the reaction, is above zero, so the rule earns a little more than bills. The test has little power: 100 days of a few hours can't show a small edge.

Refuted if its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio decides the verdict label. The source's date is 2016, so the whole sample is after it.
