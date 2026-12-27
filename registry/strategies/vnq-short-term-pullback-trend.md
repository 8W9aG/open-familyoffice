# VNQ short-term pullback trend

## In brief

- **Claim:** Buying `VNQ` after sharp five-day pullbacks in an uptrend captures its negative short-term autocorrelation.
- **Rule:** Hold `VNQ` at 12% volatility each week when 5-day return is below -2.5% and 200-day return is positive, else bills.
- **Result:** Sharpe -0.15 against `VNQ`'s +0.33 from 2005 to 2026 (drawdown -24.6% against -73.5%); rejected.

## Claim

Buying `VNQ` after sharp five-day pullbacks (`< -2.5%`) during a positive 200-day trend captures its strong negative short-term autocorrelation.

## Mechanism

`VNQ` shows a -0.157 lag-1 daily return autocorrelation (12 standard errors below zero) in `docs/tickers/VNQ.md`, consistent with Lo and MacKinlay (1990) short-horizon reversals. Restricting entries to positive 200-day trends avoids catching falling knives during secular crashes.

## Rule

Each week, hold `VNQ` scaled to 12% annualized volatility (63-day window) when trailing 5-day return is below -2.5% and trailing 200-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: positive risk-adjusted returns with low time in market. Refuted if weekly sampling misses the daily bounce, costs erode gross edge, or net Sharpe lags `VNQ`.

## Results

Backtested `2005-07-19` to `2026-12-24` (5,394 periods; `backtests/vnq-short-term-pullback-trend.json`). Net return `+1.12%/yr` at `3.99%` volatility, Sharpe `-0.148`, Sortino `-0.191`, maximum drawdown `-24.60%`, mean gross exposure `4.47%`. Buy-and-hold `VNQ` earned `+6.01%/yr`, Sharpe `+0.334`, maximum drawdown `-73.49%`. DSR `0.246`, costs consumed `47%` of pre-cost Sharpe, FF5+Mom alpha `-1.19% ± 0.97%`. Verdict: **rejected**.
