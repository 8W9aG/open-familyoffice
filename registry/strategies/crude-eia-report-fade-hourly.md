# Fade crude oil's reaction to the weekly EIA report for the rest of the session

Draw `draw-1212064227`: a revise draw for an hourly strategy in the futures market, on `crude-eia-report-drift-hourly`. This thesis was written before any test. It is a new trial in the family `crude-eia-report-drift-hourly`, so the deflated Sharpe ratio counts both trials.

## In brief

- **Claim:** WTI crude futures partly reverse, over the rest of the US afternoon, their reaction to the weekly EIA report.
- **Rule:** On each report day, hold CL against the sign of its four-hour move that spans the release, from 12:00 to 16:00 ET, else bills.
- **Result:** Sharpe -1.31 and -7.4% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 22%; rejected.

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

## The result

The test: `scripts/backtest.py crude-eia-report-fade-hourly`, on Yahoo's hourly bars of CL from 2024-07-15 to 2026-12-11 (13,716 periods), with idle cash at the three-month bill rate and UK tax. The rule reads `macro-calendar`'s `wpsr.release` times as they were known then.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.003 against the level 0.95, over 2 trials. StepM does not reject a zero alpha.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −17.0% | +10.4% |
| A year | −7.4% | +4.2% |
| Volatility | 8.8% | 0.2% |
| Sharpe ratio | −1.31 | — |
| Max drawdown | −21.6% | 0.0% |

It held CL on 127 report days, 3.6% of the hours, the same hours as the parent. Costs came to 31.1% of capital, as for the parent, because the harness estimates CL's spread from the bars' ranges. On the periods where its return differed from bills, its return less bills summed to −0.28 in logs, and costs were about −0.31 of that. So before costs it earned about +0.03 in logs over bills, in about 500 held hours. The parent, rerun on the same periods, lost about −0.11 before costs. The harness's trading-speed check says that costs take 202% of the fade's Sharpe ratio before costs.

**The thesis held only in sign, and too weakly to matter.** The return before costs, less bills, is above zero, so the reversal is not refuted as the thesis stated it. But it is about a quarter of the +0.12 that the thesis expected, and the deflated Sharpe ratio is near zero. The fade and the parent sum to a loss before costs, so neither side of CL's reaction predicts the afternoon. The likely reading is that the price responds within the first minutes, as Ye and Karali find, and that the hours from noon are noise. After the harness's costs, the rule loses to bills, as expected.

**After the source.** The split is at the publication, 2016-12-31, so the whole sample is after it. There the rule's Sharpe ratio is −0.84, and its mean excess over bills is below zero (−0.0020% a period). So the edge didn't hold after the source.

**The family.** The parent, `crude-eia-report-drift-hourly`, was rerun to count two trials. Its verdict label stays rejected: Sharpe −2.03 to 2026-12-11.

## What it did without

- **Power.** Yahoo keeps about two years of hourly bars, so the test has 127 report days of four hours each.
- **The first hour.** The harness fills one bar after the bar that it reads (#1261), so the rule enters at 12:00, an hour and a half after the release. An overshoot, if there is one, is most likely in the first minutes, which hourly bars can't reach.
- **A quoted spread.** No spread is recorded for CL, so the harness's range-based estimate overstates the costs. With CL's real spread of about one tick, the costs would be far lower, but the edge before costs is still too small to show.
- **The roll.** Yahoo's CL is the front month put end to end, unadjusted.

The spec records under `wanted` the same dataset as the parent: CL minute bars with quotes, which would let a rule fade the reaction in the minutes after the release, at the real spread.

## Literature issues opened

- None new. Issue #1517 already covers Ye and Karali (2016).
