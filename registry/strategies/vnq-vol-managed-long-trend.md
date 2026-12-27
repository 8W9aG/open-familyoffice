# VNQ volatility-managed long trend

## In brief

- **Claim:** Volatility-targeted 200-day trend following improves risk-adjusted returns on `VNQ`.
- **Rule:** Hold `VNQ` at a 12% annualized volatility target each month when its 200-day return is positive, else bills.
- **Result:** Sharpe +0.14 against `VNQ`'s +0.33 from 2005 to 2026 (drawdown -40.6% against -73.5%); rejected.

## Claim

Scaling `VNQ` to a 12% annualized volatility target whenever its trailing 200-day return is positive improves risk-adjusted returns and sharply reduces drawdowns relative to buying and holding `VNQ`.

## Mechanism

`VNQ` exhibits heavy volatility clustering (0.459 lag-1 and 0.460 lag-5 absolute-return autocorrelation) and suffered a 73.07% Global Financial Crisis crash (`docs/tickers/VNQ.md`). Moreira and Muir (2017) show that cutting equity exposure when realized volatility spikes improves Sharpe ratios because volatility rises faster than expected returns.

## Rule

Each month, hold `VNQ` scaled to a 12% annualized volatility target (63-day realized volatility window) when trailing 200-day return is positive; otherwise hold three-month Treasury bills.

## Expected and refutation

Expected: higher net Sharpe ratio and substantially smaller maximum drawdown than buy-and-hold `VNQ`. Refuted if net Sharpe fails to beat `VNQ` or fails DSR and StepM checks.

## Results

Backtested `2005-08-02` to `2026-12-24` (5,384 periods; `backtests/vnq-vol-managed-long-trend.json`). Net return `+2.68%/yr` at `11.11%` volatility, Sharpe `+0.137`, Sortino `+0.183`, maximum drawdown `-40.61%`, mean gross exposure `48.44%`. Buy-and-hold `VNQ` earned `+5.85%/yr`, Sharpe `+0.327`, maximum drawdown `-73.49%`. DSR `0.737` (below `0.95`), StepM does not reject zero alpha, FF5+Mom alpha `-2.34% ± 2.20%` ($R^2 = 28.1\%$), post-2015 OOS Sharpe `+0.07` against `+0.38`. Verdict: **rejected**.
