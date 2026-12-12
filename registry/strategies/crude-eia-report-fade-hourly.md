# Fade crude oil's reaction to the weekly EIA report for the rest of the session

Draw `draw-1212064227`: a revise draw for an hourly strategy in the futures market, on `crude-eia-report-drift-hourly`. This thesis was written before any test. It is a new trial in the family `crude-eia-report-drift-hourly`, so the deflated Sharpe ratio counts both trials.

## The claim

On the day of EIA's Weekly Petroleum Status Report, the move of WTI crude futures (CL) over the hours that span the release partly reverses over the rest of the US afternoon. A rule that holds CL short after a rise and long after a fall, from noon to 16:00 ET on report days only, earns more than bills before costs. It is not expected to earn more than bills after the harness's costs.

## What failed in the unit it revises

`crude-eia-report-drift-hourly` followed the reaction for the same hours. It was rejected: Sharpe −2.04 from 2024 to 2026. Costs came to about −0.31 in logs, and before costs it still lost about −0.12 in logs on the hours it held CL. So the move did not continue, and if anything it partly reversed. This revision tests that reversal directly, with every other part of the rule the same.

This choice of side was made after the parent's result was seen. So it is a split found after a test, and the family's trial count must carry it: the deflated Sharpe ratio counts two trials.

## The mechanism

Ye and Karali (2016) find that an unexpected change in inventories moves crude futures at once. If the price responds within minutes, the first move can overshoot: algorithmic traders and stop orders push the price past what the news is worth, and liquidity is thin in the minutes after the release. Liquidity providers who take the other side are then paid as the price comes back in the hours after. The rule takes that side late, from noon. Those who lose to it are traders who chase the morning's move into the afternoon.

## The sources

- Ye, S. and Karali, B. (2016). *The informational content of inventory announcements: Intraday evidence from crude oil futures market.* Energy Economics 59, 349–364. It was published in 2016. No page that could be read states its sample end, so the spec gives the publication year only. Issue #1517 is to review it.
- `crude-eia-report-drift-hourly` and its write-up, the parent trial in this repo.

## What the dependency graph says

The graph's edges are daily, and this rule acts within one day on one scheduled event. It reads only CL's own price and the release time. It uses no edge.

## The exact rule

- Ticker: CL, Yahoo's continuous front-month WTI futures (`CL=F`), on hourly bars.
- Event: `macro-calendar`'s `wpsr.release`, each release at its time in ET, usually Wednesday at 10:30.
- When: a release is within the last `hold: 4` hours of the time at which the rule acts, as in the parent.
- Score: 0 less CL's return over the last `window: 4` hourly bars, so the score is the negative of the parent's score.
- Sizing: one ticker, side `sign`: short CL after a rise over the window, long after a fall. Bills at every other hour.
- Timing: as in the parent, the rule holds CL from 12:00 to 16:00 ET on a report day.
- Benchmark: cash (three-month bills).
- `hold` and `window` are the parent's values, and are not tuned.

## The result expected, and what refutes it

Expected: the same report days and hours as the parent, about 126 days. Before costs, the rule earns about +0.12 in logs over bills, the parent's loss with its sign changed, less the bills it gives up. After the harness's range-based costs of about −0.31, it earns less than bills, so the verdict label is expected to be rejected.

The reversal is refuted if the rule's return before costs, less bills, is at or below zero. The harness's deflated Sharpe ratio, over two trials, decides the verdict label. The source's date is 2016, so the whole sample is after it.
