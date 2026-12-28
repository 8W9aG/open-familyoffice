# SPLV short-term pullback trend

## In brief

- **Claim:** Weekly mean-reversion entries on short-term `SPLV` pullbacks inside an uptrend earn positive risk-adjusted returns.
- **Rule:** Hold `SPLV` scaled to 10% volatility when trailing 5-day return is below -2.0% and 200-day return is positive, else bills.
- **Result:** Sharpe +0.19 against buy-and-hold's +0.67 from 2012 to 2026 (drawdown -7.3% against -36.3%, DSR 0.768); rejected.

## Claim

Entering `SPLV` on sharp five-day pullbacks while the 200-day trend remains positive captures short-horizon mean reversion with minimal drawdown.

## Mechanism

`SPLV` displays strong negative lag-1 daily autocorrelation (-0.129 against a 0.016 Bartlett SE; `docs/tickers/SPLV.md`), echoing short-horizon contrarian reversals studied by Lo and MacKinlay (1990).

## Rule

Each week, hold `SPLV` scaled to a 10% annualized volatility target (63-day window) only when trailing 5-day return is below -2.0% and trailing 200-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: high Sharpe ratio during active windows that passes DSR. Refuted if sparse exposure and weekly rebalance lag fail DSR and trail buy-and-hold.

## Results

Backtested `2012-02-28` to `2026-12-24` (3,729 periods; `backtests/splv-short-term-pullback-trend.json`). Active in only 185 of 3,729 sessions (5.0%). Net return `+2.33%/yr` at `3.37%` volatility, Sharpe `+0.190`, maximum drawdown `-7.32%`. Buy-and-hold `SPLV` earned `+9.57%/yr`, Sharpe `+0.669`, maximum drawdown `-36.30%`. DSR `0.768` (fails `0.95`), StepM fails, FF5+Mom alpha `-0.27% ± 0.77%` ($R^2 = 7.8\%$). Verdict: **rejected**.
