# SPLV versus QQQ defensive-growth duel

## In brief

- **Claim:** Monthly dual momentum between `SPLV` and `QQQ` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `SPLV` or `QQQ` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.41 against `1/N`'s +0.29 from 2000 to 2026 (drawdown -21.2% against -83.0%, DSR 0.984); candidate.

## Claim

A monthly dual-momentum switch between `SPLV` and `QQQ` scaled to a 12% volatility target delivers higher risk-adjusted returns and sharply smaller drawdowns than an equal-weight `1/N` pair.

## Mechanism

`SPLV` tilts toward utilities, financials, real estate, and consumer staples with under 1% technology exposure (`docs/tickers/SPLV.md`), creating maximal style dispersion against `QQQ`. Momentum rotation exploits multi-year leadership cycles (`docs/literature/low-volatility-cycles.md`, `docs/literature/volatility-effect-revisited.md`).

## Rule

Each month, select the stronger of `SPLV` or `QQQ` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe ratio above `1/N` and major drawdown reduction during tech bear markets. Refuted if net Sharpe fails DSR or StepM.

## Results

Backtested `2000-01-04` to `2026-12-24` (6,785 periods; `backtests/splv-qqq-defensive-growth-duel.json`). Net return `+6.03%/yr` at `11.71%` volatility, Sharpe `+0.413`, maximum drawdown `-21.20%`. Equal-weight `1/N` benchmark earned `+5.82%/yr`, Sharpe `+0.289`, maximum drawdown `-82.96%`. DSR `0.984` (passes `0.95`), StepM rejects zero alpha at 10% FWER, FF5+Mom alpha `+0.44% ± 1.48%` ($R^2 = 54.0\%$), post-2012 OOS Sharpe `+0.79` against `+1.04` benchmark. Verdict: **candidate**.
