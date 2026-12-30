# META volatility-managed trend

## In brief

- **Claim:** Volatility-managed time-series momentum on `META` exploits persistent volatility clustering and avoids prolonged capex-shock drawdowns.
- **Rule:** Monthly, hold `META` scaled to an 18% volatility target (63-day realized volatility) only when its 200-day return is positive, and three-month bills otherwise.
- **Result:** Sharpe +0.67 and +12.8% a year, against buy-and-hold's +27.6% a year (Sharpe +0.80), from 2013 to 2026, with a drawdown of 30%; candidate.

## Thesis

`META` shows strong absolute-return autocorrelation (0.106 lag 1, 0.108 lag 5) and suffered a 76.74% loss in 2021-2022 (`docs/tickers/META.md`). Combining a 200-day trend filter with 63-day volatility targeting (Moreira & Muir, 2017) should cut left-tail losses (`data_through: 2026-12-29`).

## Test and result

Backtested over 3,458 daily periods from 2013-04-02 to 2026-12-29 (`backtests/meta-vol-managed-trend.json`). Net return reached +12.79% a year at 18.45% volatility (Sharpe +0.674, Sortino +0.991), reducing maximum drawdown from -76.74% to -30.41% at a market beta of +0.52 (48.7% mean gross exposure). DSR passed (0.9938) while StepM did not, earning a **candidate** verdict. After 2015-12-31, Sharpe was +0.58 against buy-and-hold's +0.68.
