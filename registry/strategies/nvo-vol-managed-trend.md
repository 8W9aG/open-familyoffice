# NVO volatility-managed trend

## In brief

- **Claim:** Scaling `NVO` by trailing realized volatility during positive 126-day trends cuts binary clinical-readout and derating drawdowns while preserving risk-adjusted return across 45 years.
- **Rule:** Monthly, hold `NVO` scaled by 63-day realized volatility to a 10% annualized target when its 126-day return is positive, and hold three-month Treasury bills otherwise.
- **Result:** +7.8% a year after costs against +13.8% for buy-and-hold, from 1981 to 2026, with a drawdown of 15.9%; candidate.

## Details

- **Status:** prelive
- **Horizon:** monthly
- **Universe:** `NVO`
- **Benchmark:** `NVO` bought and held
- **Source:** Moreira and Muir (2017); Lakdawalla (2018); `docs/tickers/NVO.md`

## Backtest summary

Across 11,381 trading days (`1981-11-03` to `2026-12-31`), `nvo-vol-managed-trend` returned +7.84% a year at 9.29% annualized volatility (Sharpe +0.45, Sortino +0.65, max drawdown −15.90% versus −74.83% for buy-and-hold `NVO`). It passed both the deflated Sharpe ratio (0.999) and StepM multiple-testing checks, kept FF5+momentum market beta at +0.146 (`R² = 0.074`, alpha +2.30% ± 1.33%/yr), and nearly doubled buy-and-hold's Sharpe ratio in the 11-year post-2015 out-of-sample window (+0.56 versus +0.31). Empirical daily-return correlation against seven prior deep-dive flagships peaked at +0.182 (`avgo-gld-invvol-barbell`) and was +0.095 against `tsla-curve-steep-trend` and +0.063 against `hims-vol-managed-trend`.
