# SPLV volatility-managed long trend

## In brief

- **Claim:** Monthly volatility-managed trend following on `SPLV` improves risk-adjusted return over buy-and-hold `SPLV`.
- **Rule:** Hold `SPLV` scaled to 10% annualized volatility when trailing 200-day return is positive, else hold three-month Treasury bills.
- **Result:** Sharpe +0.35 against buy-and-hold's +0.67 from 2012 to 2026 (drawdown -27.6% against -36.3%, DSR 0.910); rejected.

## Claim

Scaling `SPLV` to a 10% volatility target whenever its 200-day return is positive improves Sharpe ratio and cuts crash drawdown compared with buy-and-hold `SPLV`.

## Mechanism

Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`) show that scaling down equity exposure when recent volatility rises can improve Sharpe ratios. `SPLV` shows strong volatility clustering (0.419 lag-1 absolute return autocorrelation) and fell 36.25% in March 2020 (`docs/tickers/SPLV.md`).

## Rule

Each month, hold `SPLV` scaled to a 10% annualized volatility target (63-day window) whenever its trailing 200-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe ratio above buy-and-hold `SPLV` with smaller drawdown. Refuted if trend lag and volatility scaling cut net Sharpe below buy-and-hold and fail DSR.

## Results

Backtested `2012-03-02` to `2026-12-24` (3,726 periods; `backtests/splv-vol-managed-long-trend.json`). Net return `+4.66%/yr` at `10.30%` volatility, Sharpe `+0.349`, maximum drawdown `-27.61%`. Buy-and-hold `SPLV` earned `+9.55%/yr`, Sharpe `+0.667`, maximum drawdown `-36.30%`. DSR `0.910` (fails `0.95`), StepM fails, FF5+Mom alpha `-3.07% ± 1.96%` ($R^2 = 50.2\%$), post-2015 OOS Sharpe `+0.36` against `+0.70` benchmark. Verdict: **rejected**.
