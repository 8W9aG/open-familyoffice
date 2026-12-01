# FOMC three-day window on long-term Treasuries

Draw `draw-1201224431`: an explore draw for an hourly strategy in the bonds market. This thesis is committed before any test.

## The claim

Hold `TLT` (iShares 20+ Year Treasury Bond ETF) during the 48-hour window centered on each scheduled FOMC statement: from 24 hours before the 14:00 ET release to 24 hours after it. Hold three-month Treasury bills on all other hours. This captures Hillenbrand's (2025) three-day FOMC window around long-term Treasury yield declines, earning a higher net Sharpe ratio and a smaller drawdown than buying and holding `TLT`.

## The mechanism

Hillenbrand (2025) shows that a narrow three-day window around FOMC meetings (the day before, the day of, and the day after) accounts for nearly the entire secular decline in long-term US Treasury yields from 1980 to 2021. Yield movements outside those windows are largely transitory and wash out over time.

In Hillenbrand's model, bond markets learn about long-run interest-rate trends through Federal Reserve communications, policy rate paths and Summary of Economic Projections rather than repricing those trends continuously. Investors who hold long-duration Treasuries all year bear full interest-rate and inflation volatility outside meetings without earning the secular drift. Concentrating duration inside the scheduled FOMC window captures the announcement-window repricing and pre-announcement risk premium while earning Treasury bills for roughly 90% of the year and trading only about eight times a year.

## The sources

- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies* 38(4), 981–1013. Only its citation and published summary findings were read here, not the full paper's tables or post-2021 robustness checks. A literature issue will be opened for a full review.
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371 (`docs/literature/pre-fomc-drift.md`, already reviewed in this repo), which documents pre-announcement returns in equities (`pre-fomc-drift` trades `SPY` daily).
- The 24-hour pre-statement and 24-hour post-statement bounds map Hillenbrand's three-day window (day −1 through day +1 around the 14:00 ET statement) onto hourly bars using the interpreter's `before` and `after` operators on `macro-calendar` `fomc.statement` (`scheduled` field, known from 1 January of each year with no look-ahead).

## The exact rule

- Tickers: `TLT` (iShares 20+ Year Treasury Bond ETF, 1 bp quoted spread), from Yahoo Finance.
- Datasets: `macro-calendar` / `fomc.statement` (registered as untradable ticker `FOMC-STATEMENT` in this PR).
- Horizon: `hourly`.
- Parameters: `lead_hours: 24`, `trail_hours: 24`.
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `before(macro-calendar, fomc.statement, lead_hours, scheduled) or after(macro-calendar, fomc.statement, trail_hours, scheduled)`.
- Sizing: `weights: equal`, `side: long` (100% `TLT` inside the 48-hour scheduled FOMC window, 100% three-month Treasury bills otherwise).
- Benchmark: the default, `TLT` bought and held.

## The result expected, and what refutes it

Expected: positive average gross return across scheduled FOMC windows, minimal transaction costs (about eight round trips a year at TLT's 1 bp spread), a smaller maximum drawdown than `TLT` buy-and-hold, and a higher net Sharpe ratio than `TLT`. Because Yahoo Finance keeps about 730 calendar days of hourly bars (roughly 23 scheduled meetings in 2024–2026), statistical power is low.

Refuted if the average gross return across the 2024–2026 FOMC windows is at or below zero, if the net Sharpe ratio is below `TLT` buy-and-hold, or if the deflated Sharpe ratio fails the harness's 0.95 level.
