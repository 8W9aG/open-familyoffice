# TSLA and XLE energy-transition barbell

## In brief

- **Claim:** Pairing `TSLA` with fossil-fuel equities (`XLE`) under a 63-day trend gate and 12% inverse-volatility scaling smooths energy-inflation regime shifts without gold or Treasury overlap.
- **Rule:** Each month, hold whichever of `TSLA` and `XLE` has positive 63-day return, weighted inversely by 63-day volatility to a 12% target, holding Treasury bills otherwise.
- **Result:** Sharpe +0.34 and +5.3% a year, against 1/N buy and hold's +19.0% a year, from 1999 to 2026, with a drawdown of 27.7%; candidate.

## Details

- **Status:** prelive
- **Result:** `candidate` — net `+5.34%/yr`, Sharpe `+0.34`, max drawdown `-27.69%`, DSR `0.962`, `Mkt-RF +0.246` (`backtests/tsla-xle-energy-barbell.json`).
- **Horizon:** monthly
- **Universe:** `TSLA`, `XLE`

## Thesis

`TSLA` (electrification and grid storage) and `XLE` (fossil-fuel producers) respond oppositely to energy inflation and interest-rate shocks: in 2022 `XLE` surged while `TSLA` fell 65% (`docs/tickers/TSLA.md`; Nykvist and Nilsson 2015). Pairing `TSLA` and `XLE` in a 63-day trend-filtered inverse-volatility barbell targeting 12% volatility should smooth macro regime transitions with zero overlap with prior gold or Treasury barbells.

## How it trades

At each monthly rebalance, select whichever of `TSLA` and `XLE` has positive trailing 63-day return and size qualifying sleeves inversely by 63-day volatility to a 12% annualized target, holding Treasury bills otherwise.

## What could go wrong

- `XLE` begins in 1998 while `TSLA` lists in 2010, so pre-2010 results reflect `XLE` alone.
- Simultaneous risk-off crashes in equities and oil can hit both sleeves before monthly exits trigger.

## The result

`candidate` over 1999-04-05 to 2026-12-31 (6,980 trading days): `+5.34%/yr` net at `11.25%` annual volatility, Sharpe `+0.34`, Sortino `+0.48`, and max drawdown `-27.69%` versus `-72.86%` for 1/N buy-and-hold (`+22.68%/yr`, Sharpe `+0.65`). DSR passes at `0.962`, StepM fails, FF5+momentum alpha is `+0.90% ± 1.92%/yr` with `Mkt-RF +0.246` (`R² 0.180`), and post-2015 OOS Sharpe is `+0.67` versus `+0.79` for buy-and-hold. Eleven years of pre-TSLA `XLE` history diluted full-sample Sharpe. Max daily correlation to prior flagships is `0.270`.
