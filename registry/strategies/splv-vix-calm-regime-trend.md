# SPLV VIX calm-regime trend

## In brief

- **Claim:** Holding `SPLV` only when `VIXCLS` is below 25 and 126-day trend is positive improves Sharpe ratio over buy-and-hold.
- **Rule:** Hold `SPLV` scaled to 10% volatility each week when `VIXCLS` is below 25 and 126-day return is positive, else bills.
- **Result:** Sharpe +0.13 against buy-and-hold's +0.68 from 2011 to 2026 (drawdown -23.8% against -36.3%, DSR 0.700); rejected.

## Claim

Filtering `SPLV` by `VIXCLS < 25` and positive 126-day trend avoids high-volatility crash days and improves net Sharpe ratio over buy-and-hold `SPLV`.

## Mechanism

Across 2011 to 2026, `SPLV` averaged +0.068% per day in calm VIX conditions versus -0.864% per day in high-stress spikes (`docs/tickers/SPLV.md`). Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`) motivate cutting exposure during volatility regimes.

## Rule

Each week, hold `SPLV` scaled to a 10% annualized volatility target (63-day window) whenever FRED `VIXCLS` is below 25 and trailing 126-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe ratio and lower drawdown than buy-and-hold `SPLV`. Refuted if exiting during volatility spikes misses rapid rebounds and fails DSR.

## Results

Backtested `2011-11-08` to `2026-12-24` (3,804 periods; `backtests/splv-vix-calm-regime-trend.json`). Net return `+2.53%/yr` at `8.39%` volatility, Sharpe `+0.135`, maximum drawdown `-23.83%`. Buy-and-hold `SPLV` earned `+9.71%/yr`, Sharpe `+0.682`, maximum drawdown `-36.30%`. DSR `0.700` (fails `0.95`), StepM fails, FF5+Mom alpha `-2.61% ± 2.00%` ($R^2 = 25.8\%$), post-2015 OOS Sharpe `+0.27` against `+0.70` benchmark. Verdict: **rejected**.
