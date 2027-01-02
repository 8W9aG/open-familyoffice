# TSLA and EMB emerging-debt barbell

## In brief

- **Claim:** Pairing `TSLA` with USD emerging-market sovereign bonds (`EMB`) under a 63-day trend gate and 10% inverse-volatility scaling adds an orthogonal credit anchor unused in prior deep dives.
- **Rule:** Each month, hold whichever of `TSLA` and `EMB` has positive 63-day return, weighted inversely by 63-day volatility to a 10% target, holding Treasury bills otherwise.
- **Result:** Sharpe +0.30 and +3.8% a year, against 1/N buy and hold's +21.8% a year, from 2008 to 2026, with a drawdown of 29.2%; rejected.

## Details

- **Status:** prelive
- **Result:** `rejected` — net `+3.85%/yr`, Sharpe `+0.30`, max drawdown `-29.15%`, DSR `0.900`, `Mkt-RF +0.181` (`backtests/tsla-emb-em-debt-barbell.json`).
- **Horizon:** monthly
- **Universe:** `TSLA`, `EMB`

## Thesis

Pairing `TSLA` with USD-denominated emerging-market sovereign bonds (`EMB`) combines electric-vehicle and energy-storage growth with an orthogonal sovereign-credit sleeve unused in prior deep dives (Moreira and Muir 2017; Nykvist and Nilsson 2015; `docs/tickers/TSLA.md`). Applying a 63-day trend filter and 63-day inverse-volatility scaling to a 10% target should dampen drawdowns while preserving low equity beta and cross-strategy orthogonality.

## How it trades

At each monthly rebalance, select whichever of `TSLA` and `EMB` has positive trailing 63-day return and weight qualifying sleeves inversely by 63-day volatility to a 10% annualized target, holding Treasury bills otherwise.

## What could go wrong

- `EMB` begins in late 2007 before `TSLA` lists in 2010, so the first 2.5 years reflect `EMB` alone.
- Global dollar liquidity shocks can pressure both `EMB` and `TSLA` simultaneously.

## The result

`rejected` over 2008-04-02 to 2026-12-31 (4,718 trading days): `+3.85%/yr` net at `8.97%` annual volatility, Sharpe `+0.30`, Sortino `+0.40`, and max drawdown `-29.15%` versus `-73.28%` for 1/N buy-and-hold (`+30.22%/yr`, Sharpe `+0.76`). DSR misses at `0.900` and StepM fails. FF5+momentum alpha is `+0.66% ± 2.06%/yr` with `Mkt-RF +0.181` (`R² 0.198`), and post-2015 OOS Sharpe is `+0.40` versus `+0.79` for buy-and-hold. Max daily correlation to prior flagships is `0.266`.
