# SPLV versus VIG low-volatility dividend-growth duel

## In brief

- **Claim:** Monthly dual momentum between `SPLV` and `VIG` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `SPLV` or `VIG` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.31 against `1/N`'s +0.57 from 2007 to 2026 (drawdown -27.6% against -47.0%, DSR 0.917); rejected.

## Claim

A monthly dual-momentum switch between `SPLV` and `VIG` scaled to a 12% volatility target improves risk-adjusted returns over holding both defensive equity ETFs equally.

## Mechanism

`SPLV` selects low-volatility S&P 500 stocks while `VIG` selects ten-year dividend growers. Testing momentum rotation between them evaluates whether switching between pure low volatility and dividend growth adds value beyond static diversification (`docs/literature/understanding-defensive-equity.md`, `docs/literature/volatility-effect-revisited.md`).

## Rule

Each month, select the stronger of `SPLV` or `VIG` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe ratio above `1/N` with lower drawdown. Refuted if net Sharpe trails `1/N` and fails DSR.

## Results

Backtested `2007-03-02` to `2026-12-24` (4,987 periods; `backtests/splv-vig-lowvol-growth-duel.json`). Net return `+4.23%/yr` at `11.47%` volatility, Sharpe `+0.311`, maximum drawdown `-27.56%`. Equal-weight `1/N` benchmark earned `+8.86%/yr`, Sharpe `+0.569`, maximum drawdown `-47.01%`. DSR `0.917` (fails `0.95`), StepM fails, FF5+Mom alpha `-2.37% ± 1.66%` ($R^2 = 54.9\%$), post-2012 OOS Sharpe `+0.56` against `+0.92` benchmark. Verdict: **rejected**.
