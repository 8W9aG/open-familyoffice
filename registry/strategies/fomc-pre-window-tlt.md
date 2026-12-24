# Pre-FOMC window on long-term Treasuries

Draw `draw-1202003418`: a revision draw for an hourly strategy in the bonds market, revising `fomc-window-tlt`. This thesis is committed before any test.

## In brief

- **Claim:** Bonds rise before each FOMC statement, so holding TLT before it beats bills.
- **Rule:** Hold TLT from 24 hours before each scheduled FOMC statement until 2 hours before it, else bills.
- **Result:** Sharpe +0.51 and +5.3% a year, against bills' +4.4% a year, from 2024 to 2026, with a drawdown of 1%, under decision rule version 6 (#1562); rejected.

## The claim

Hold `TLT` (iShares 20+ Year Treasury Bond ETF) only during the pre-announcement window before each scheduled FOMC statement: entering when the statement is within 24 hours (`lead_hours: 24`) and exiting once it is within 2 hours (`cutoff_hours: 2`), cleanly before the 14:00 ET release. Hold three-month Treasury bills on all other hours, and benchmark directly against `cash` (three-month Treasury bills).

This revision addresses the two flaws diagnosed in `fomc-window-tlt`:

1. **Benchmarking against `TLT` hid zero excess return over bills.** `fomc-window-tlt` earned a `paper trade` label and +1.41 headline Sharpe ratio almost entirely by sitting in 4.4% three-month Treasury bills 93.8% of the time while `TLT` fell −9.1%. Its Sharpe ratio over bills was 0.00 a period, and its 23-meeting gross price return averaged only +4.56 bps (t = +0.16). Setting `benchmark: cash` tests whether the FOMC bond window adds net return over Treasury bills at all.
2. **Holding through the 14:00 ET announcement and 24 hours after mixes two distinct regimes.** `fomc-window-tlt` held `TLT` from 24 hours before to 24 hours after each scheduled statement (`before(24) or after(24)`). Cutting off the position 2 hours before the 14:00 ET release isolates the pre-FOMC risk-premium drift documented by Pan and Peng (2024) from the two-sided policy-rate surprise at 14:00 ET and post-announcement repricing.

## The mechanism

Pan and Peng (2024) decompose Hillenbrand's (2025) three-day FOMC Treasury window and document positive long-term Treasury bond returns (falling long-term yields) specifically ahead of scheduled FOMC announcements, driven by an ex-ante risk-premium and macro-uncertainty channel rather than the monetary policy decision itself. Long-term bond investors who are averse to unscheduled policy and inflation uncertainty reduce duration risk ahead of FOMC meetings or pay liquidity providers to warehouse duration risk before the statement drops; patient holders who step in for the pre-announcement run-up collect that risk premium.

By contrast, once the 14:00 ET statement and press conference arrive, yields respond primarily to the sign of the monetary policy surprise, and Brooks, Katz and Lustig (2018) show that post-FOMC bond drift follows the direction of the target-rate shock rather than drifting unconditionally upward. Exiting at the 12:30 ET bar close (13:30 ET, 30 minutes before the 14:00 ET statement) avoids both the 14:00 ET jump risk and the 24-hour post-announcement window while keeping trading costs tiny (about eight round trips a year at `TLT`'s 1 bp spread).

## The sources

- Pan, J. and Peng, Q. (2024). The pre-FOMC drift and the secular decline in long-term interest rates. Shanghai Advanced Institute of Finance (SAIF), SSRN Working Paper 4764451. Only its abstract and summary findings were read here, not the full paper's tables or post-2023 checks. A literature issue will be opened for a full review.
- Brooks, J., Katz, M. and Lustig, H. (2018, rev. 2019). Post-FOMC announcement drift in U.S. bond markets. NBER Working Paper 25127. Only its abstract and summary findings were read here. A literature issue will be opened for a full review.
- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies* 38(4), 981–1013 (literature issue #1084).
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371 (`docs/literature/pre-fomc-drift.md`, already reviewed in this repo), which originally reported no significant pre-FOMC drift in Treasuries over its 1994–2011 sample.

## The exact rule

- Tickers: `TLT` (iShares 20+ Year Treasury Bond ETF, 1 bp quoted spread), from Yahoo Finance.
- Datasets: `macro-calendar` / `fomc.statement` (`scheduled` field, known from 1 January of each year with no look-ahead).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lead_hours: 24`, `cutoff_hours: 2`.
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `before(macro-calendar, fomc.statement, lead_hours, scheduled) and not before(macro-calendar, fomc.statement, cutoff_hours, scheduled)`.
  - On US equity hourly bars (stamped at bar start `09:30`–`15:30` ET) ahead of a `14:00` ET scheduled statement, `when` turns true at `14:30` ET on day −1 (23.5 hours before 14:00 ET) and stays true through `11:30` ET on day 0 (2.5 hours before 14:00 ET). At `12:30` ET on day 0 (1.5 hours before 14:00 ET), `before(2)` turns true so `when` turns false and the strategy exits at the 12:30 ET bar close (13:30 ET), 30 minutes before the statement release.
- Sizing: `weights: equal`, `side: long` (100% `TLT` inside the pre-FOMC window, 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: positive average gross return across the ~23 scheduled pre-FOMC windows (higher per-hour return and lower volatility than `fomc-window-tlt`'s 48-hour window), low transaction costs (under 10% of gross Sharpe), and positive net excess return over `cash`. Because Yahoo Finance retains only about 730 calendar days of hourly bars (~23 scheduled meetings), statistical power remains low and a modest true pre-FOMC drift (Pan and Peng report roughly 0.8 bps of 10-year yield drop per day-before window, or roughly 10–15 bps on long-duration bonds) may not clear the harness's 0.95 deflated Sharpe ratio and StepM gates against cash.

Refuted if the average gross return across the ~23 pre-FOMC windows is at or below zero, if mean excess return over `cash` after costs and tax is at or below zero, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py fomc-pre-window-tlt`, on Yahoo Finance hourly `TLT` bars and `macro-calendar` `fomc.statement` from 2024-01-04 to 2026-12-01 (5,072 periods, 23 scheduled FOMC meetings). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR US stock costs (using `TLT`'s 1 bp quoted spread). The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/fomc-pre-window-tlt.json`) has a DSR of 0.585, against 1.000 before. The failed gating checks are: deflated Sharpe ratio, StepM. The text below is from the run before the change.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (DSR 1.000 against 0.95, over 1 trial), excess after costs and tax (+0.000005 a period over `cash`), and position (mean gross exposure 2.27%, above the 1% floor) all passed. **StepM failed:** at a 10% family-wise error rate, StepM on alpha does not reject zero over this 23-meeting hourly sample. Mean excess over market competitor `AGG` was +0.000021 a period.

| Metric | Strategy, net | Cash (`DTB3`) | Original `fomc-window-tlt`, net |
| --- | --- | --- | --- |
| Total | +16.3% | +13.4% | +14.5% |
| A year | +5.3% | +4.4% | +4.8% |
| Volatility | 1.7% | 0.3% | 3.4% |
| Sharpe ratio | +2.98 | +16.41 | +1.41 |
| Max drawdown | −0.8% | 0.0% | −3.1% |

Annualized excess Sharpe ratio over three-month Treasury bills is **+0.51** (`+0.0121` a period, versus `+0.0028` a period in `fomc-window-tlt`), adding +2.9 percentage points total (+0.9%/yr) net of costs and tax over `cash`. Mean gross exposure was 2.3% (5 hourly bars per scheduled meeting), and turnover was 0.9% a rebalance (~8 round trips a year). Costs summed to 0.5% of capital over nearly three years, taking only 3% of the Sharpe ratio before costs (well within Carver's limit of a third).

**The signal before costs.** Splitting `fomc-window-tlt`'s original 48-hour window into the pre-announcement slice (`before(24) and not before(2)`) versus the statement and post-24-hour slice (`before(2) or after(24)`) confirms the mechanism in this sample:

| Slice | Observations | Mean gross (bps) | t-stat | Hit rate | Compounded price return |
| --- | --- | --- | --- | --- | --- |
| Pre-FOMC window (by meeting) | 23 | +11.51 | +0.88 | 43.48% | +2.64% |
| Pre-FOMC window (hourly bars) | 115 | +2.30 | +0.89 | 52.17% | +2.64% |
| Statement + post-24h window (by meeting) | 23 | −7.21 | −0.35 | 56.52% | −1.75% |
| Statement + post-24h window (hourly bars) | 202 | −0.82 | −0.35 | 45.54% | −1.75% |
| Outside 48h FOMC windows (hourly bars) | 4,755 | −0.39 | −0.93 | 49.97% | −18.72% |

**Did the thesis hold? Partially, and with the exact power limitation anticipated before testing.** Every directional improvement predicted by the revision materialized: dropping the 14:00 ET release and post-announcement 24-hour window (which lost −7.21 bps/meeting, −1.75% compounded) raised the gross FOMC-window gain from +4.56 bps/meeting (`fomc-window-tlt`) to +11.51 bps/meeting (+2.64% compounded), halved portfolio volatility (3.4% → 1.7%), shrank max drawdown nearly fourfold (−3.1% → −0.8%), and pushed net returns +0.9%/yr ahead of `cash` (excess Sharpe +0.51). However, benchmarking honestly against `cash` stripped away `fomc-window-tlt`'s illusory `paper trade` status: across only 23 meetings, `t = +0.88` is far from significant (StepM fails), and fewer than half of the 23 pre-FOMC windows were positive (10 of 23; median −2.9 bps, range −62.0 to +166.6 bps), so the average rests heavily on right-tail bond rallies.

## What it did without

- **A multi-decade sample.** Yahoo Finance caps hourly history at ~730 calendar days (23 scheduled FOMC meetings here). Testing the same pre-FOMC day-before window on daily `TLT` bars back to 2002 (~190 meetings) is needed for genuine statistical power.
- **Macro-attention conditioning.** Pan and Peng (2024) find the pre-FOMC Treasury drift is strongest when ex-ante macro uncertainty or attention (MAI) is elevated; this rule holds unconditionally before every scheduled meeting.
- **The full papers.** We read only the abstracts and summary findings of Pan and Peng (2024) and Brooks, Katz and Lustig (2018) before testing. #1138 and #1139 ask for full reviews.

## Literature issues opened

- #1138: Pan and Peng (2024), *The pre-FOMC drift and the secular decline in long-term interest rates* (SSRN 4764451).
- #1139: Brooks, Katz and Lustig (2018, rev. 2019), *Post-FOMC announcement drift in U.S. bond markets* (NBER Working Paper 25127).
