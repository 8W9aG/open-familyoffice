# Long-term Treasuries over the Tokyo and London session before the FOMC

Draw `draw-1203024938`: a revision draw for an hourly strategy in the bonds market, revising `fomc-pre-window-tlt`. It is a new trial in the `fomc-window-tlt` family. This thesis is committed before any test.

## In brief

- **Claim:** Bonds rise in the window before each FOMC statement that spans the Tokyo and London sessions, so holding TLT then beats bills.
- **Rule:** Hold TLT from the US close two days before each scheduled FOMC statement to 11:30 New York time the day before, else bills.
- **Result:** Sharpe +0.29 and +2.3% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 3%; rejected.

## The claim

Hold `TLT` (iShares 20+ Year Treasury Bond ETF) from the US close two days before each scheduled FOMC statement (16:00 ET on day −2) to 11:30 ET on day −1, the last `TLT` bar close before the London close. Hold three-month Treasury bills at all other times. The benchmark is `cash`.

## What failed before, and what this changes

`fomc-pre-window-tlt` held `TLT` from 14:30 ET on day −1 to 13:30 ET on day 0. It earned +11.51 bps a meeting (t = +0.88, 10 of 23 meetings positive), and StepM failed. Its sibling `fomc-pre-window-tlt-macro` added CPI and payroll windows, and StepM still failed (t = +1.17).

Both units put the window in the wrong place. The current draft of the source (Pan and Peng, 2026) measures the drift with Treasury futures by the hour. The drift starts at the Tokyo open, 19:00 ET on day −2, and peaks at the London close, 12:00 ET on day −1. Over that window the 10-year Treasury earns about +7.26 bps (t = 2.82). From 12:00 ET to 17:00 ET on day −1 it earns about −2.05 bps (t = −1.76). So `fomc-pre-window-tlt` entered after the drift had ended and held through the span that gives some of it back.

This revision changes only the window. It keeps the ticker, the benchmark and the event series.

## The mechanism

Pan and Peng attribute the drift to a risk premium, not to news about the decision. Holders of long duration bear the uncertainty about policy before the meeting. That uncertainty resolves first in the Treasury market, during the Tokyo and London hours before the meeting starts. The term-premium part of the 10-year yield drives the drop, and the MOVE index falls before the announcement. The holders who sell duration before the meeting pay the premium. A holder who keeps duration over those hours earns it. The paper also finds that high labor-market uncertainty (the unemployment macro attention index) predicts a larger drift.

`TLT` trades only in US hours, so the rule can't enter at 19:00 ET. It enters at the 16:00 ET close on day −2 and gets the overnight move in the first `TLT` bar of day −1. The span from 16:00 ET to 19:00 ET adds little, because futures trade little then.

## The sources

- Pan, J. and Peng, Q. (2026). The pre-FOMC drift in long-term Treasury bonds. Working paper, Shanghai Advanced Institute of Finance. First draft 31 May 2023; current draft 2 June 2026. It was first circulated as "The pre-FOMC drift and the secular decline in long-term interest rates" (SSRN 4764451, literature issue #1138). Its main sample runs from September 1994 to December 2025, with 250 scheduled FOMC announcements. The futures figure by the hour uses January 2004 to June 2025. **Sample end: 2025-12-31** (the paper states December 2025). **Published: 2026-06-02** (the current draft). The PDF was read from the author's page (http://en.saif.sjtu.edu.cn/junpan/FOMC_new.pdf). The abstract, the introduction and section 3.1 were read here.
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371 (`docs/literature/pre-fomc-drift.md`). They found no Treasury drift in the 24 hours before the statement. That is the window that `fomc-pre-window-tlt` used.
- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies* 38(4), 981–1013 (#1084).

## The exact rule

- Ticker: `TLT`, Yahoo Finance hourly bars, 1 bp quoted spread.
- Dataset: `macro-calendar` / `fomc.statement`, field `scheduled` (known from 1 January of each year).
- Horizon: `hourly`. Benchmark: `cash` (FRED `DTB3`).
- Parameters: `lead_hours: 47`, `cutoff_hours: 28`.
- Score: `price`. Sizing: `weights: equal`, `side: long`.
- Condition: `before(fomc.statement, lead_hours) and not before(fomc.statement, cutoff_hours)`.
  - The statement is at 14:00 ET on day 0. The 15:30 ET bar on day −2 starts 46.5 hours before it, so the condition is true there. The 14:30 ET bar starts 47.5 hours before, so the condition is false there. The rule acts on the 15:30 bar and fills at 16:00 ET.
  - The 09:30 ET bar on day −1 starts 28.5 hours before, so the condition is still true. The 10:30 ET bar starts 27.5 hours before, so the condition is false, and the exit fills at that bar's close, 11:30 ET.
  - So the rule holds `TLT` from 16:00 ET on day −2 to 11:30 ET on day −1: the overnight move and two US-hour bars.

## The result expected, and what refutes it

Expected: a positive mean gross `TLT` return a meeting over the 23 meetings in Yahoo's hourly span (2024–2026). The 10-year's +7.26 bps, at `TLT`'s duration of about 16 against a 10-year zero's 10, is about +11 bps a meeting. That is about the same as `fomc-pre-window-tlt`'s +11.51 bps, but with fewer hours held, so with less volatility. Positive net excess over `cash`. Costs well inside a third of the gross Sharpe ratio. With 23 meetings, StepM will probably still fail.

Refuted if the mean gross `TLT` return over the held windows is at or below zero, if the mean excess over `cash` after costs and tax is at or below zero, or if the deflated Sharpe ratio over the family's trials is below 0.95. A mean gross return a meeting below `fomc-pre-window-tlt`'s +11.51 bps also counts against the claim that the window was in the wrong place.

## The result

The test: `scripts/backtest.py fomc-tokyo-london-tlt`, on Yahoo Finance hourly `TLT` bars and `macro-calendar` `fomc.statement` from 2024-01-04 to 2026-12-02 (5,078 periods, 23 scheduled meetings). It is trial 4 in the `fomc-window-tlt` family. Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR US stock costs, with `TLT`'s 1 bp spread. The returns are before UK tax.

**Verdict label: rejected.** The look-ahead oracle passed. These checks failed:

- Deflated Sharpe ratio: 0.827 against 0.95, over the family's 4 trials.
- StepM: at a 10% family-wise error rate, it does not reject zero alpha.
- Excess after costs and tax: −0.000003 a period over `cash`.
- Position: mean gross exposure 0.91%, under the 1% floor.

| Metric | Strategy, net | Cash (`DTB3`) | `fomc-pre-window-tlt`, net |
| --- | --- | --- | --- |
| Total | +11.5% | +13.5% | +16.3% |
| A year | +3.8% | +4.4% | +5.3% |
| Volatility | 2.1% | 0.3% | 1.7% |
| Sharpe ratio over bills | −0.28 | — | +0.51 |
| Max drawdown | −3.1% | 0.0% | −0.8% |

Costs summed to 0.5% of capital, 4% of the Sharpe ratio before costs. The excess over the market competitor `AGG` was +0.000012 a period.

**The signal before costs.** Gross `TLT` close-to-close returns a meeting, in three slices of the last two days before each statement:

| Slice | Meetings | Mean (bps) | Median (bps) | t-stat | Positive |
| --- | --- | --- | --- | --- | --- |
| 16:00 ET day −2 to 11:30 ET day −1 (this rule) | 23 | −4.12 | −0.11 | −0.25 | 11 |
| 11:30 ET to 16:00 ET day −1 | 23 | +18.03 | +16.27 | +2.56 | 15 |
| 16:00 ET day −1 to 13:30 ET day 0 | 23 | +12.37 | +5.08 | +0.97 | 12 |

The meeting of 7 November 2024 decides the mean. Its day −2 was election day, and `TLT` fell 304 bps from the close of 5 November to 11:30 ET on 6 November. Without that meeting, the rule's mean is +9.5 bps over 22 meetings. That is still less than the +11.51 bps of `fomc-pre-window-tlt`.

**Did the thesis hold? No.** The thesis expected about +11 bps a meeting in the window where the source finds the drift. In 2024–2026 that window earned −4.12 bps a meeting, and the result failed every refutation test that the thesis set. The afternoon of day −1, which the source finds is negative (−2.05 bps, t = −1.76, on the 10-year), was the best slice here (+18.03 bps, t = +2.56). This slice was found after the test, by looking at three slices of one sample. It isn't a result. A rule built on it would be a new trial, and it would need a sample other than this one.

**After the source.** The source's sample ends on 2025-12-31. The 1,604 periods after it had a mean excess of +0.000002 a period over `cash`, and the 3,474 periods before it had −0.000006. Neither side is evidence with this few meetings.

**The family.** Rerunning the family at 4 trials changed no verdict. `fomc-window-tlt` stays rejected (DSR 0.891), and `fomc-pre-window-tlt` (DSR 1.000) and `fomc-pre-window-tlt-macro` (DSR 0.989) stay candidates.

## What it did without

- **The source's window.** `TLT` trades only in US hours, so the rule enters at 16:00 ET, not at the Tokyo open at 19:00 ET. The rule holds the US close to Tokyo open as well, and Treasury futures trade little in that span. So this is a small difference from the source's window, but it isn't the same window.
- **The source's instrument.** The source measures the 10-year zero-coupon yield and Treasury futures. `TLT` holds bonds of 20 years and more, so its duration is about 16.
- **A long sample.** Yahoo keeps about 730 days of hourly bars, so the test has 23 meetings. One meeting with an election in its window decided the mean. Hourly Treasury futures since 2004 (`wanted`) would give about 170 meetings.
- **The uncertainty condition.** The source finds that high labor-market attention (UMAI) gives a larger drift. This rule holds before every meeting.

## Literature issues opened

None. #1138 asks for a review of Pan and Peng under its first title. A comment on #1138 gives the new title, the current draft's date and the PDF's address.
