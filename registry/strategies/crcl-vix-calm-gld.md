# CRCL and GLD calm-volatility regime filter

## In brief

- **Claim:** Gating a `CRCL` and `GLD` inverse-volatility barbell on calm equity volatility (`VIXCLS <= 20`) avoids high-VIX left-tail losses while keeping market beta near zero.
- **Rule:** Each month, hold each of `CRCL` and `GLD` with positive 63-day return when `VIXCLS` is at or below 20, weighted inversely by 42-day volatility to a 10% volatility target.
- **Result:** Sharpe +0.22 and +3.1% a year, against buy and hold's +9.0% a year, from 2005 to 2026, with a drawdown of 28.9%; rejected.

## The claim

`CRCL` lost `-8.42%` on its single Condition 4 high-VIX session and carries a `2.61` equity beta (`docs/tickers/CRCL.md`). Stepping into three-month Treasury bills whenever `VIXCLS` exceeds `20` should avoid stress-regime crashes (Diop, Chevallier & Sanhaji, 2024).

## The mechanism

Applying `VIXCLS <= 20` alongside the 63-day positive-trend filter moves the entire book to cash during equity volatility spikes, sizing active sleeves inversely by 42-day volatility.

## The sources

- Diop, P. O., Chevallier, J., & Sanhaji, B. (2024). Collapse of Silicon Valley Bank and USDC Depegging: A Machine Learning Experiment. *FinTech*, 3(4), 569–590 (`docs/literature/svb-collapse-usdc-depegging.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `GLD`.
- Macro series: `fred.VIXCLS`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0 and series(fred.VIXCLS) <= 20`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `CRCL` and `GLD`.

## The result expected, and what refutes it

Expected: higher Sharpe and lower drawdown than the unfiltered barbell (`crcl-gld-invvol-barbell`). Refuted if gating out high-VIX regimes lowers Sharpe or misses DSR `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-vix-calm-gld` over `2005-03-02` to `2026-12-31` (`5,494` trading days). Record: `backtests/crcl-vix-calm-gld.json`.

## The result

**Rejected.** Although equity beta stayed negligible (`Mkt-RF = +0.010`, `R² = 0.009`) and post-2023 out-of-sample Sharpe reached `+1.44` versus `+0.53`, full-sample net return fell to `+3.07%` a year at `6.75%` volatility for a Sharpe of `+0.22`, drawdown `-28.91%`, DSR `0.846` (below `0.95`), and FF5+Mom alpha `+1.57%/yr`. Applying a VIX cap to both assets ejected `GLD` during the exact high-volatility crises where gold earns its safe-haven return.
