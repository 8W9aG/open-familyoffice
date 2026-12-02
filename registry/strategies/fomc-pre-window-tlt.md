# Pre-FOMC window on long-term Treasuries

Draw `draw-1202003418`: a revision draw for an hourly strategy in the bonds market, revising `fomc-window-tlt`. This thesis is committed before any test.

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
