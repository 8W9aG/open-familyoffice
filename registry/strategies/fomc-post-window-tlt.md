# Post-FOMC window on long-term Treasuries

Draw `draw-1204225249`: a revise draw for an hourly strategy in the bonds market, on `fomc-window-tlt`. This thesis is committed before any test.

## The claim

Long-term Treasuries rise after each scheduled FOMC statement, from the statement to the close of the next trading day. So holding `TLT` in that window only, and three-month Treasury bills at all other times, earns more than bills.

## The mechanism

Hillenbrand (2025) finds that the three days around FOMC meetings carry nearly the whole secular decline in long-term US Treasury yields from 1980 to 2021. His explanation is that bond markets learn about the long-run path of rates from the Fed's communications: the statement, the press conference and the projections. These come out at 14:00 ET and after it. A holder of duration in this window is paid for the risk that the communications move the long-run rate. The loser is the holder of duration outside the windows, who bears the rate risk without the drift.

What failed in the family: `fomc-window-tlt` held the 24 hours before and after each statement, and its gain came from bills, not from `TLT` (+4.56 bps a meeting, t = +0.16). Four later trials held only the hours *before* the statement (`fomc-pre-window-tlt`, `fomc-pre-window-tlt-macro`, `fomc-tokyo-london-tlt`, `fomc-tokyo-london-zn`), and all four were rejected. No trial has held only the hours *after* the statement, which is where the communications that Hillenbrand's mechanism needs come out. This trial tests that half by itself, against bills.

## The sources

- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies*. Sample end: 2021, as `fomc-window-tlt` records it. Published: 2025. The full text could not be read here (SSRN refused the fetch); #1084 asks for a full review.

## The exact rule

- Ticker: `TLT`, hourly bars from Yahoo Finance.
- Dataset: `macro-calendar` / `fomc.statement`, field `scheduled` (known from 1 January of each year, so no look-ahead).
- Parameter: `trail_hours: 26`. An hourly bar is held when a scheduled statement falls in the 26 hours up to it. The window starts at the 14:00 ET statement and ends at 16:00 ET on the next day, the close of day +1.
- Signal: `price` (a positive constant whenever the condition holds). Sizing: `weights: equal`, `side: long`. So 100% `TLT` in the window, else bills.
- Benchmark: `cash` (three-month Treasury bills), so that the test measures the window's edge, not the escape from the 2024 bond sell-off.
- `family: fomc-window-tlt`.

## The result expected, and what refutes it

Expected: a mean return over bills above zero, and a Sharpe ratio over bills above zero, with about eight round trips a year at TLT's 1 bp spread. Yahoo keeps about 730 days of hourly bars (about 23 meetings), so the power is low, and the deflated Sharpe ratio counts six trials in the family.

Refuted if the mean excess return over bills is at or below zero, or if the harness rejects the unit.
