# 10-year Treasury futures from the Tokyo open to the London close before the FOMC

Draw `draw-1204043300`: a revision draw for an hourly strategy in the bonds market, revising `fomc-tokyo-london-tlt`. It is a new trial in the `fomc-window-tlt` family, and the earlier units stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** 10-year Treasury futures rise from the Tokyo open to the London close before each FOMC statement, so holding them then beats bills.
- **Rule:** Hold ZN from 19:00 New York time two days before each scheduled FOMC statement to noon the day before, else bills.
- **Result:** Return +3.9% a year against bills' +4.2% from 2024 to 2026, Sharpe -0.30, with a drawdown of 1%; rejected.

## The claim

Hold the 10-year US Treasury note future (`ZN`) from the Tokyo open two days before each scheduled FOMC statement (19:00 ET on day −2) to the London close the day before it (12:00 ET on day −1). Hold three-month Treasury bills at all other times. The benchmark is `cash`. The future earns more than bills over these windows, after costs.

## What failed before, and what this changes

`fomc-tokyo-london-tlt` held `TLT` from 16:00 ET on day −2 to 11:30 ET on day −1. Its record now runs on Alpha Vantage's hourly `TLT` bars from 2002 to 2026 (#1360). There, StepM rejected zero alpha and the excess over `cash` after costs was positive. Two checks failed:

- The deflated Sharpe ratio: 0.850 against 0.95, over the family's 4 trials.
- The position: mean gross exposure 0.82%, under the 1% floor. `TLT` trades only in US hours, so the rule held only the overnight move and two US-hour bars a meeting.

Its write-up names two places where it did without the source: the window and the instrument. `TLT` can't trade at the Tokyo open, and the source measures 10-year Treasuries, not bonds of 20 years and more.

This revision changes the instrument to `ZN`, which trades on CME Globex nearly 23 hours a day. So the rule can hold the source's exact window, from the Tokyo open to the London close, on the source's own instrument. It keeps the event series, the benchmark and the side. The window is 17 hours a meeting in place of about 3 bars, so the mean gross exposure is expected to be above the 1% floor.

The cost of this change is the sample. Yahoo keeps hourly `ZN` bars only from 2024-07-15, so the test has about 19 meetings, not the 190 of `TLT`'s long history. The test can't pass the deflated Sharpe ratio or StepM on that sample unless the drift is large. Its purpose is to test the source's exact window and instrument out of the source's futures sample, which ends in June 2025.

## The mechanism

Pan and Peng attribute the drift to a risk premium, not to news about the decision. Holders of long duration bear the uncertainty about policy before the meeting. That uncertainty resolves first in the Treasury market, in the Tokyo and London hours before the meeting starts. The term-premium part of the 10-year yield drives the drop, and the MOVE index falls before the announcement. The holders who sell duration before the meeting pay the premium. A holder who keeps duration over those hours earns it.

## The sources

- Pan, J. and Peng, Q. (2026). The pre-FOMC drift in long-term Treasury bonds. Working paper, Shanghai Advanced Institute of Finance. First draft 31 May 2023; current draft 2 June 2026. It was first circulated as "The pre-FOMC drift and the secular decline in long-term interest rates" (SSRN 4764451, literature issue #1138). Its main sample runs from September 1994 to December 2025, with 250 scheduled FOMC announcements. Its figure by the hour uses Treasury futures from January 2004 to June 2025. Over the window from the Tokyo open on day −2 to the London close on day −1, the 10-year earns about +7.26 bps (t = 2.82). From 12:00 ET to 17:00 ET on day −1 it earns about −2.05 bps (t = −1.76). **Sample end: 2025-12-31** (the paper states December 2025). **Published: 2026-06-02** (the current draft). As `fomc-tokyo-london-tlt` records, the PDF was read from the author's page (http://en.saif.sjtu.edu.cn/junpan/FOMC_new.pdf).
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371 (`docs/literature/pre-fomc-drift.md`).

## The exact rule

- Ticker: `ZN`, Yahoo's continuous front-month 10-year note future (`ZN=F`), hourly bars. Yahoo stamps 23 bars a day in New York time: 00:00 to 16:00 and 18:00 to 23:00. Each bar is stamped at its start.
- Dataset: `macro-calendar` / `fomc.statement`, field `scheduled` (known from 1 January of each year).
- Horizon: `hourly`. Benchmark: `cash` (FRED `DTB3`).
- Parameters: `lead_hours: 44`, `cutoff_hours: 27`.
- Score: `price`. Sizing: `weights: equal`, `side: long`, gross 1 (one dollar of notional for each dollar of capital).
- Condition: `before(fomc.statement, lead_hours) and not before(fomc.statement, cutoff_hours)`. `before(h)` is true at a bar whose start is less than `h` hours, or exactly `h` hours, before the event.
  - The statement is at 14:00 ET on day 0. The 18:00 ET bar on day −2 starts 44 hours before it, so the condition is true there. The 16:00 ET bar starts 46 hours before, so it is false there, and there is no 17:00 ET bar. The rule acts on the 18:00 bar and fills at its close, 19:00 ET: the Tokyo open.
  - The 10:00 ET bar on day −1 starts 28 hours before, so the condition is still true. The 11:00 ET bar starts 27 hours before, so `before(27)` is true and the condition is false. The exit fills at that bar's close, 12:00 ET: the London close.
  - So the rule holds `ZN` from 19:00 ET on day −2 to 12:00 ET on day −1, 17 hourly bars a meeting.

## The result expected, and what refutes it

Expected: a positive mean gross `ZN` return a meeting over the held windows. The source's +7.26 bps is for the 10-year. `ZN`'s duration is about 6 against a 10-year zero's 10, so the expected return is about +4 bps a meeting. A fill on `ZN` costs about half of a 1/64-point tick plus commission each way, so the costs take a large part of that. The mean gross exposure is above 1%. With about 19 meetings, the deflated Sharpe ratio and StepM will probably fail.

Refuted if the mean gross `ZN` return a meeting over the held windows is at or below zero, or if the mean excess over `cash` after costs and tax is at or below zero. It is also refuted if the deflated Sharpe ratio over the family's trials is below 0.95. With 19 meetings, a positive mean that fails the deflated Sharpe ratio is not evidence for the claim.

## The result

The test: `scripts/backtest.py fomc-tokyo-london-zn`, on Yahoo's hourly `ZN` bars and `macro-calendar` `fomc.statement` from 2024-07-15 to 2026-12-04 (13,666 periods, 19 scheduled meetings). It is trial 5 in the `fomc-window-tlt` family. Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay the futures cost model with `ZN`'s spread. The returns are before UK tax. The record's returns confirm the window: on the meeting of 18 June 2025, the first held return is the bar that ends at 19:00 ET on 16 June, and the last is the bar that ends at 12:00 ET on 17 June.

**Verdict label: rejected.** The look-ahead oracle passed, and the position check passed (mean gross exposure 2.36%). These checks failed:

- Deflated Sharpe ratio: 0.180 against 0.95, over the family's 5 trials.
- StepM: at a 10% family-wise error rate, it does not reject zero alpha.
- Excess after costs and tax: −0.000001 a period over `cash`.

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +9.6% | +10.3% |
| A year | +3.9% | +4.2% |
| Volatility | 0.8% | — |
| Sharpe ratio over bills | −0.38 | — |
| Max drawdown | −1.2% | 0.0% |

Costs summed to 0.5% of capital, 5% of the Sharpe ratio before costs.

**The signal before costs.** Gross `ZN` close-to-close returns a meeting, from the bars that Yahoo keeps:

| Slice | Meetings | Mean (bps) | Median (bps) | t-stat | Positive |
| --- | --- | --- | --- | --- | --- |
| 19:00 ET day −2 to 12:00 ET day −1 (this rule) | 19 | −0.25 | +7.02 | −0.03 | 13 |
| 12:00 ET day −1 to 14:00 ET day 0 | 19 | −2.20 | −2.84 | −0.39 | 6 |

The meeting of 7 November 2024 decides the mean again. The window ran from 19:00 ET on election day to noon the next day, and `ZN` fell 116 bps over it. Without that meeting, the mean is +6.2 bps over 18 meetings, near the +4 bps that the thesis expected. That exclusion was chosen after the test, so it isn't a result. The span from the London close to the statement was negative (−2.20 bps), as the source finds (−2.05 bps on the 10-year). In 2024–2026, `TLT` gained +18.03 bps in that span (`fomc-tokyo-london-tlt`), so the two instruments don't agree there.

**Did the thesis hold? No.** The mean gross return a meeting was −0.25 bps, at or below zero, and the excess after costs was below zero. Both are refutations that the thesis set. 13 of 19 meetings were positive and the median was +7.02 bps, so the sign of most meetings agreed with the source. But one large loss outweighed them, and 19 meetings can't tell a drift of +4 bps from noise. The change of instrument fixed the position failure of `fomc-tokyo-london-tlt` (2.36% against 0.82%). It did not give a signal.

**After the source.** The source's sample ends on 2025-12-31. The 7 meetings after it had a mean gross return of +8.96 bps (t = +1.17, 5 positive), and the 12 meetings before it had −5.62 bps (t = −0.52). By periods, the mean excess over `cash` was +0.0000008 a period after the split and −0.0000013 before. Seven meetings are not evidence.

**The family, and a harness fix.** This trial exposed a fault in the family's DSR (#1891, fixed by #1892). Before the fix, the `ZN` record covered only 2024–2026, and each `TLT` member's run counted it as flat, less the bill rate, from 2002. That made the `ZN` trial's ratio −0.108 a period against +0.001 to +0.008 for the others, and every `TLT` member's DSR fell to 0.000. After the fix, each member's ratio uses only the periods that its record spans. The rerun at 5 trials changed no verdict. Each member stays rejected: `fomc-window-tlt` (DSR 0.453), `fomc-pre-window-tlt` (0.188), `fomc-pre-window-tlt-macro` (0.082), and `fomc-tokyo-london-tlt` (0.536, and StepM now also fails). Issue #1893 reruns the other families whose members span different dates.

## What it did without

- **A long sample.** Yahoo keeps hourly `ZN` bars only from July 2024, so the test has 19 meetings. The source's futures sample has about 170. Hourly Treasury futures from Databento since 2010 (`wanted`) would give about 130 meetings on the exact window.
- **A continuous contract.** Yahoo's `ZN=F` puts one contract after another without an adjustment. Yahoo moves to the next contract near expiry, in the second half of March, June, September and December, which is near some meetings. No held window shows a roll's gap. In each window, the largest move of one bar was 7 to 21 bps, at 08:00 to 11:00 ET, when US data come out. The one exception is election night, 51 bps at 21:00 ET on 5 November 2024.
- **The uncertainty condition.** The source finds that high labor-market attention (UMAI) gives a larger drift. This rule holds before every meeting.

## Literature issues opened

None. #1138 asks for a review of Pan and Peng under its first title, and `fomc-tokyo-london-tlt` added the current draft's title and address there.
