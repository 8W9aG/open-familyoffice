# META VIX-regime volatility-targeted equity

## In brief

- **Claim:** Holding volatility-targeted `META` only when `VIXCLS` is below 25 avoids stress-regime crashes and improves risk-adjusted performance over passive holding.
- **Rule:** Monthly, hold `META` scaled to an 18% volatility target (63-day realized volatility) when FRED `VIXCLS` is below 25, and three-month bills otherwise.
- **Result:** Sharpe +0.81 and +15.7% a year, against buy-and-hold's +29.6% a year (Sharpe +0.84), from 2012 to 2026, with a drawdown of 26%; candidate.

## Thesis

`docs/tickers/META.md` shows that `META` averaged -0.521% and -0.575% per day with nearly double normal volatility during high-`VIXCLS` stress regimes (conditions 3 and 4). Stepping into bills when `VIXCLS` hits 25 and targeting 18% volatility in calm regimes should compress drawdowns and equity beta (`data_through: 2026-12-29`).

## Test and result

Backtested over 3,599 daily periods from 2012-09-05 to 2026-12-29 (`backtests/meta-vix-regime-vol-target.json`). Net return reached +15.72% a year at 18.18% volatility (Sharpe +0.808, Sortino +1.251), cutting maximum drawdown from -76.74% to -26.36% and cutting market beta to +0.42 (mean gross exposure 51.0%). DSR passed (0.9989) while StepM did not, earning a **candidate** verdict. After 2015-12-31, Sharpe reached +0.81 against buy-and-hold's +0.68.
