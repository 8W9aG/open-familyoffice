# SPLV versus SCHD low-volatility dividend duel

## In brief

- **Claim:** Monthly dual momentum between `SPLV` and `SCHD` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `SPLV` or `SCHD` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.34 against `1/N`'s +0.75 from 2012 to 2026 (drawdown -33.5% against -34.6%, DSR 0.903); rejected.

## Claim

A monthly dual-momentum switch between `SPLV` and `SCHD` scaled to a 12% volatility target improves risk-adjusted returns over holding both defensive ETFs equally.

## Mechanism

Novy-Marx (2014) (`docs/literature/understanding-defensive-equity.md`) argues that profitability and value explain defensive equity returns. Rotating between pure low volatility (`SPLV`) and profitability-screened dividend value (`SCHD`) tests whether momentum captures style leadership between two defensive benchmarks.

## Rule

Each month, select the stronger of `SPLV` or `SCHD` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe above `1/N` buy-and-hold. Refuted if high correlation between defensive ETFs creates whipsaw and lag below `1/N`.

## Results

Backtested `2012-03-02` to `2026-12-24` (3,726 periods; `backtests/splv-schd-lowvol-dividend-duel.json`). Net return `+4.83%/yr` at `11.79%` volatility, Sharpe `+0.337`, maximum drawdown `-33.54%`. Equal-weight `1/N` benchmark earned `+10.81%/yr`, Sharpe `+0.754`, maximum drawdown `-34.61%`. DSR `0.903` (fails `0.95`), StepM fails, FF5+Mom alpha `-3.95% ± 2.08%` ($R^2 = 57.6\%$), post-2012 OOS Sharpe `+0.47` against `+0.92` benchmark. Verdict: **rejected**.
