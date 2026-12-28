# SPLV versus TLT defensive duration barbell

## In brief

- **Claim:** Monthly dual momentum between `SPLV` and `TLT` with volatility targeting outperforms an equal-weight pair.
- **Rule:** Hold the stronger of `SPLV` or `TLT` by 126-day return when its 200-day return is positive, scaled to 12% volatility, else bills.
- **Result:** Sharpe +0.10 against `1/N`'s +0.36 from 2003 to 2026 (drawdown -24.4% against -28.0%, DSR 0.683); rejected.

## Claim

A monthly dual-momentum switch between `SPLV` and `TLT` scaled to a 12% volatility target diversifies equity crashes and delivers higher risk-adjusted returns than buy-and-hold `1/N`.

## Mechanism

Chow, Hsu, Kuo, and Li (2014) (`docs/literature/low-volatility-construction-methods.md`) show that low-volatility equities share interest-rate duration with bonds. Testing a trend-filtered `SPLV`/`TLT` barbell measures whether long Treasuries still diversify `SPLV` across both deflationary crashes and inflationary rate shocks.

## Rule

Each month, select the stronger of `SPLV` or `TLT` by trailing 126-day return whenever its trailing 200-day return is positive, scaled to a 12% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: net Sharpe above `1/N` and lower drawdown. Refuted if shared duration exposure and Treasury bear markets drag net Sharpe below `1/N` and fail DSR.

## Results

Backtested `2003-06-03` to `2026-12-24` (5,930 periods; `backtests/splv-tlt-defensive-duration-barbell.json`). Net return `+2.30%/yr` at `10.33%` volatility, Sharpe `+0.098`, maximum drawdown `-24.41%`. Equal-weight `1/N` benchmark earned `+5.17%/yr`, Sharpe `+0.359`, maximum drawdown `-28.00%`. DSR `0.683` (fails `0.95`), StepM fails, FF5+Mom alpha `+0.27% ± 2.06%` ($R^2 = 2.4\%$), post-2012 OOS Sharpe `+0.24` against `+0.62` benchmark. Verdict: **rejected**.
