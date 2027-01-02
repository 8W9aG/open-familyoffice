# TSLA versus XLE energy-transition spread

## In brief

- **Claim:** A market-neutral monthly relative-momentum long-short spread between `TSLA` and `XLE` with inverse-volatility leg weights captures energy-transition leadership shifts at near-zero equity beta.
- **Rule:** Each month, rank `TSLA` and `XLE` on 63-day return and hold the leader long and laggard short using 63-day inverse-volatility weights to a 10% target.
- **Result:** Sharpe -0.12 and -0.4% a year, against cash's +1.6% a year, from 2010 to 2026, with a drawdown of 43.5%; rejected.

## Details

- **Status:** prelive
- **Result:** `rejected` — net `-0.39%/yr`, Sharpe `-0.12`, max drawdown `-43.48%`, DSR `0.310`, `Mkt-RF +0.008` (`backtests/tsla-xle-transition-spread.json`).
- **Horizon:** monthly
- **Universe:** `TSLA`, `XLE`

## Thesis

Electrification (`TSLA`) and hydrocarbon energy (`XLE`) alternate multi-quarter leadership across oil-price and rate regimes (Nykvist and Nilsson 2015; `docs/tickers/TSLA.md`). A market-neutral monthly relative-momentum long-short spread with inverse-volatility leg sizing to a 10% volatility target should earn regime-rotation alpha with near-zero equity beta and minimal correlation to prior strategies.

## How it trades

At each monthly rebalance, rank `TSLA` and `XLE` by trailing 63-day return. Hold the leader long and the laggard short using 63-day inverse-volatility leg weights scaled to a 10% annualized volatility target.

## What could go wrong

- Rapid oil or rate reversals can whipsaw a 63-day relative-momentum switch.
- Shorting `TSLA` during sudden upside squeezes can generate sharp single-month losses.

## The result

`rejected` over 2010-10-04 to 2026-12-31 (4,086 trading days): `-0.39%/yr` net at `11.13%` annual volatility, Sharpe `-0.12`, Sortino `-0.17`, and max drawdown `-43.48%`. DSR fails at `0.310` and StepM fails. Equity beta was near zero (`Mkt-RF +0.008`, `R² 0.028`, max daily correlation to prior flagships `0.043`), but monthly switching between `TSLA` and `XLE` suffered severe whipsaw and `TSLA` short-squeeze losses (`-1.87% ± 2.83%/yr` FF5+momentum alpha).
