# SPLV ten-year yield cap trend

## In brief

- **Claim:** Holding `SPLV` only when 10-year Treasury yields sit below 4.5% and trend is positive beats buy-and-hold `SPLV`.
- **Rule:** Hold `SPLV` scaled to 10% volatility each week when `DGS10` is below 4.5% and 126-day return is positive, else bills.
- **Result:** Sharpe +0.17 against buy-and-hold's +0.68 from 2011 to 2026 (drawdown -24.4% against -36.3%, DSR 0.744); rejected.

## Claim

Exiting `SPLV` whenever 10-year Treasury yields exceed 4.5% or trailing 126-day return turns negative avoids bond-proxy drawdowns and improves Sharpe ratio.

## Mechanism

Chow, Hsu, Kuo, and Li (2014) (`docs/literature/low-volatility-construction-methods.md`) show that low-volatility portfolios carry material interest-rate duration. `SPLV` holds heavy utilities, financials, and REIT weights and shows a +0.32 beta to `AGG` (`docs/tickers/SPLV.md`).

## Rule

Each week, hold `SPLV` scaled to a 10% annualized volatility target (63-day window) whenever FRED `DGS10` is below 4.5% and trailing 126-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher Sharpe ratio and shallower drawdown than buy-and-hold `SPLV`. Refuted if sitting in cash during 2023–2026 high-yield rallies cuts Sharpe below buy-and-hold and fails DSR.

## Results

Backtested `2011-11-08` to `2026-12-24` (3,804 periods; `backtests/splv-rate-cap-trend.json`). Net return `+2.84%/yr` at `8.44%` volatility, Sharpe `+0.169`, maximum drawdown `-24.38%`. Buy-and-hold `SPLV` earned `+9.71%/yr`, Sharpe `+0.682`, maximum drawdown `-36.30%`. DSR `0.744` (fails `0.95`), StepM fails, FF5+Mom alpha `-2.87% ± 1.97%` ($R^2 = 30.6\%$), post-2012 OOS Sharpe `+0.33` against `+0.80` benchmark. Verdict: **rejected**.
