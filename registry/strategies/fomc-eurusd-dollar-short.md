# Long EUR/USD around scheduled FOMC announcements

Draw `draw-1202060203`: an explore draw for an hourly strategy in the fx market. This thesis is committed before any test.

## The claim

Hold `EURUSD` long (long euro, short US dollar) from 24 hours before each scheduled Federal Open Market Committee (FOMC) policy statement through 3 hours after the statement (`17:00` New York FX close on FOMC day), and hold three-month US Treasury bills at all other hours.

Following Mueller, Tahbaz-Salehi and Vedolin (2017), short-USD / long-foreign-currency positions earn a monetary-policy uncertainty risk premium around scheduled FOMC announcements. Restricting exposure to the eight scheduled FOMC windows per year keeps trading frequency tiny (~8 round trips a year, avoiding the 1,500-fill cost blow-up of `eurusd-us-hours`), aiming to earn positive net excess return above three-month Treasury bills (`benchmark: cash`) after IBKR costs, FX carry, and UK tax, with trading costs inside Carver's one-third limit.

## The mechanism

Mueller, Tahbaz-Salehi and Vedolin (2017) show that going short the US dollar and long major foreign currencies (including the euro) around scheduled FOMC announcements earns disproportionately large excess returns compared with non-announcement days. Their equilibrium model attributes this premium to financially constrained global intermediaries who absorb US dollar liquidity and currency demand while bearing heightened monetary-policy uncertainty ahead of the Federal Reserve's decision. As uncertainty resolves into and through the announcement, investors who hold foreign currency against the dollar collect compensation for that risk.

Entering 24 hours before the `14:00` New York statement (matching Lucca & Moench 2015's pre-FOMC window) and holding through `17:00` New York time (`post_hours: 3`, the standard New York FX close) captures both the pre-announcement uncertainty build-up and the announcement resolution in a single trade per meeting. Because the position is long `EURUSD` (no short leg required to short the US dollar), UK tax applies cleanly, and trading only eight times per year prevents hourly FX spread estimates from dominating returns.

Two caveats make this an honest out-of-sample test: (1) Yahoo Finance provides only ~2–3 years of hourly FX bars (~22–23 FOMC meetings), limiting statistical power for `StepM`, and (2) Mueller et al. (2017) note that FOMC short-USD returns are strongest for high-interest-rate currencies and during monetary easing, whereas US short rates exceeded Eurozone short rates during `2024–2026` (negative EUR–USD carry).

## The sources

- Mueller, P., Tahbaz-Salehi, A., & Vedolin, A. (2017). Exchange rates and monetary policy uncertainty. *Journal of Finance*, 72(3), 1213–1252 (<https://doi.org/10.1111/jofi.12499>). Only its citation, abstract, and summary findings were read here; a literature issue will be opened for a full review.
- Lucca, D. O., & Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance*, 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md` (motivates the 24-hour pre-statement window).
- `eurusd-us-hours` and `fomc-window-tlt` / `fomc-pre-window-tlt` (this registry): establish the hourly `EURUSD` spread constraint (#1175) and the `macro-calendar/fomc.statement` event window.
- Parameters (`pre_hours: 24`, `post_hours: 3`) are fixed before testing from the 24-hour pre-FOMC window and the 3-hour gap between the `14:00` ET FOMC release and the `17:00` ET FX close, with no tuning.

## The exact rule

- Ticker: `EURUSD` (`EURUSD=X`, Yahoo Finance hourly bars).
- Dataset: `macro-calendar` / `fomc.statement` (scheduled FOMC policy statement timestamps, zero backfill delay).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `pre_hours: 24`, `post_hours: 3`.
- Signal (`score`): `price` (long `EURUSD` whenever the FOMC window holds).
- Condition (`when`): `before(macro-calendar, fomc.statement, pre_hours) or after(macro-calendar, fomc.statement, post_hours)`.
- Sizing: `weights: equal`, `side: long` (+100% `EURUSD` forward exposure inside the `[−24h, +3h]` FOMC window, earning spot return plus EUR–USD short-rate carry alongside `DTB3`; idle in three-month Treasury bills outside the window).

## The result expected, and what refutes it

Expected: a positive mean gross `EURUSD` return across the ~22–23 scheduled FOMC windows in `2024–2026`, very low total trading costs (well below 1% of capital and inside Carver's one-third trading-speed limit), and positive net excess return after costs and UK tax over the `cash` benchmark, passing `DSR` (0.95).

Refuted if mean excess return over `cash` after costs and UK tax is at or below zero, if `DSR` fails 0.95, if trading costs exceed Carver's one-third limit, or if gross `EURUSD` returns across the FOMC `[−24h, +3h]` windows are zero or negative (showing that the short-USD FOMC announcement premium did not hold for `EURUSD` in `2024–2026`).
