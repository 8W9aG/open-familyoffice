# Long-term Treasuries over the Tokyo and London session before the FOMC

Draw `draw-1203024938`: a revision draw for an hourly strategy in the bonds market, revising `fomc-pre-window-tlt`. It is a new trial in the `fomc-window-tlt` family. This thesis is committed before any test.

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
