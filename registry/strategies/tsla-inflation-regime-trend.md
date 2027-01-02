# TSLA inflation-discipline trend

## In brief

- **Claim:** Conditioning a 63-day volatility-managed `TSLA` trend rule on contained breakeven inflation (`T10YIE` at or below its 126-day mean) sidesteps inflation-shock valuation compression.
- **Rule:** Each month, hold `TSLA` at a 12% volatility target when its 63-day return is positive and `T10YIE` is at or below its 126-day mean, holding Treasury bills otherwise.
- **Result:** Sharpe +0.28 and +3.4% a year, against buy and hold's +41.5% a year, from 2010 to 2026, with a drawdown of 17.4%; rejected.

## Details

- **Status:** prelive
- **Result:** `rejected` — net `+3.40%/yr`, Sharpe `+0.28`, max drawdown `-17.40%`, DSR `0.873`, `Mkt-RF +0.084` (`backtests/tsla-inflation-regime-trend.json`).
- **Horizon:** monthly
- **Universe:** `TSLA` (conditioned on FRED `T10YIE`)

## Thesis

Rising inflation expectations compress long-duration equity multiples and raise raw-material costs for lithium-ion battery packs (Nykvist and Nilsson 2015; `docs/tickers/TSLA.md`). Conditioning `TSLA`'s 63-day trend rule on contained 10-year breakeven inflation (`T10YIE` at or below its 126-day average) with 12% volatility targeting should sidestep inflation-shock drawdowns such as 2022 while keeping low beta and low correlation with prior strategies.

## How it trades

At each monthly rebalance, hold `TSLA` scaled by 63-day inverse volatility to a 12% annualized target when its 63-day return is positive and `T10YIE` is at or below its 126-day mean; otherwise hold three-month Treasury bills.

## What could go wrong

- Reflationary rallies can lift `TSLA` while breakeven inflation rises above its 126-day mean.
- Double gating cuts time in market and may miss early breakout months.

## The result

`rejected` over 2010-10-04 to 2026-12-31 (4,086 trading days): `+3.40%/yr` net at `6.86%` annual volatility, Sharpe `+0.28`, Sortino `+0.42`, and max drawdown `-17.40%` versus `-73.63%` for `TSLA` buy-and-hold (`+41.51%/yr`, Sharpe `+0.87`). DSR misses at `0.873` and StepM fails. FF5+momentum alpha is `+0.99% ± 1.67%/yr` with `Mkt-RF +0.084` (`R² 0.065`), and post-2015 OOS Sharpe is `+0.59` versus `+0.80` for buy-and-hold. Requiring falling breakeven inflation sidelined the strategy during the 2020–2021 reflationary surge. Max daily correlation to prior deep-dive flagships is `0.132`.
