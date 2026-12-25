# Post-FOMC window on long-term Treasuries

Draw `draw-1204225249`: a revise draw for an hourly strategy in the bonds market, on `fomc-window-tlt`. This thesis is committed before any test.

## In brief

- **Claim:** Long-term Treasuries rise after each FOMC statement, so holding TLT from the statement to the next day's close beats bills.
- **Rule:** Hold TLT from each scheduled FOMC statement to 16:00 ET the next day, else bills.
- **Result:** Sharpe +0.19 and +2.4% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 11%; rejected.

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

## The result

The test: `scripts/backtest.py fomc-post-window-tlt`, on hourly `TLT` bars and `macro-calendar` `fomc.statement` from 2002-07-30 to 2026-12-03 (42,785 periods, 204 scheduled meetings). This sample is much longer than the 23 meetings that the thesis expected. It is trial 6 in the `fomc-window-tlt` family. Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the benchmark. Fills pay IBKR US stock costs, with `TLT`'s 1 bp spread. The returns are before UK tax.

**Verdict label: rejected.** The look-ahead oracle passed, and so did the excess check (+0.000004 a period over `cash`) and the position check (mean gross exposure 4.1%). These checks failed:

- Deflated Sharpe ratio: 0.264 against 0.95, over the family's 6 trials.
- StepM: at a 10% family-wise error rate, it does not reject zero alpha.

| Metric | Strategy, net | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +81.8% | +53.8% |
| A year | +2.5% | +1.8% |
| Volatility | 3.5% | 0.2% |
| Sharpe ratio | +0.21 | — |
| Max drawdown | −10.3% | 0.0% |

Costs summed to 5.1% of capital over 24 years, 6% of the Sharpe ratio before costs. The excess over the market competitor `AGG` was +0.000003 a period.

**The window, a meeting at a time.** The excess over bills, after costs, summed over each meeting's window:

| Meetings | Count | Mean (bps) | t-stat | Positive |
| --- | --- | --- | --- | --- |
| All | 204 | +8.97 | +1.04 | 53.4% |
| To 2021 (the source's sample) | 162 | +12.07 | +1.32 | 54.9% |
| From 2022 | 42 | −3.03 | −0.13 | 47.6% |

**Did the thesis hold? No.** The mean excess over bills is above zero, so the first refutation test passed. But the harness rejects the unit, and the second test refutes it. The window earned about +9 bps a meeting, with a t-statistic of +1.04 over 204 meetings. That is too weak to tell from noise, and the deflated Sharpe ratio, over six trials, is far under the level.

**After the source.** The source's sample ends on 2021-12-31. The 8,645 periods after it had a mean excess of −0.0000015 a period over `cash`, and the 34,140 periods before it had +0.0000057. So the small gain was in the source's own sample, and it did not hold after it.

**The family.** Rerunning the family at 6 trials changed no verdict. Every member stays rejected: `fomc-window-tlt` (DSR 0.442), `fomc-pre-window-tlt` (0.180), `fomc-pre-window-tlt-macro` (0.077), `fomc-tokyo-london-tlt` (0.525) and `fomc-tokyo-london-zn` (0.168). The half after the statement did no better than the half before it.

## What it did without

- **The source's text.** SSRN refused the fetch, so the rule rests on the paper's published summary and the dates that `fomc-window-tlt` records. #1084 asks for a full review. The review may find that the decline is in the day before or the day of the meeting, not after the statement.
- **The surprise's sign.** The rule holds `TLT` long after every statement. A rule that holds duration only after a dovish surprise would need a measure of the surprise, such as the move in fed funds futures in the 30 minutes after the statement. No registered dataset gives it.
- **Yields, not a fund.** `TLT` is a 20+ year bond fund. Hillenbrand measures the 10-year yield. A 10-year future (`ZN`) has hourly bars only from 2024 here.

## Literature issues opened

None. #1084 already covers Hillenbrand (2025).
