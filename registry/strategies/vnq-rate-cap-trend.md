# VNQ ten-year yield cap trend

## In brief

- **Claim:** Holding `VNQ` only when nominal 10-year Treasury yields sit below 4.5% and trend is positive improves risk-adjusted returns.
- **Rule:** Hold `VNQ` at 12% volatility each week when `DGS10 < 4.5` and 126-day return is positive, else bills.
- **Result:** Sharpe +0.29 against `VNQ`'s +0.36 from 2005 to 2026 (drawdown -21.2% against -73.5%); rejected.

## Claim

Holding `VNQ` only when nominal 10-year Treasury yields (`DGS10`) stay below 4.5% and `VNQ`'s 126-day trend is positive reduces rate-shock drawdowns compared with buying and holding `VNQ`.

## Mechanism

Banati et al. (2015) document a positive contemporaneous 10-year bond beta for equity REITs, whereas Pierzak (2025) argues REITs still compound in rising-rate expansions. This rule tests whether a hard 4.5% nominal yield ceiling helps or harms net returns over 2004–2026.

## Rule

Each week, hold `VNQ` scaled to 12% annualized volatility (63-day window) when FRED `DGS10` is below 4.5% and trailing 126-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: lower drawdown than `VNQ`, with ambiguous Sharpe impact if the cap misses high-yield expansions. Refuted if net Sharpe fails to beat `VNQ` or fails DSR and StepM checks.

## Results

Backtested `2005-04-05` to `2026-12-24` (5,467 periods; `backtests/vnq-rate-cap-trend.json`). Net return `+4.19%/yr` at `9.03%` volatility, Sharpe `+0.292`, Sortino `+0.396`, maximum drawdown `-21.20%`, mean gross exposure `41.47%`. Buy-and-hold `VNQ` earned `+6.76%/yr`, Sharpe `+0.362`, maximum drawdown `-73.49%`. DSR `0.913` (below `0.95`), StepM does not reject zero alpha, FF5+Mom alpha `+0.70% ± 1.85%` ($R^2 = 15.8\%$). Verdict: **rejected**.

**2026-12-29:** [`vnq-yield-over-treasury`](vnq-yield-over-treasury.md) is trial 2 in this family. With two trials, the deflated Sharpe ratio of this rule is 0.887, and its verdict is still **rejected**.
