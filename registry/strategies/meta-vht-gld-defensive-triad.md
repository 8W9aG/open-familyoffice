# META, VHT, and GLD defensive-growth triad

## In brief

- **Claim:** Pairing `META` with defensive healthcare equity (`VHT`) and physical gold (`GLD`) under trend-filtered inverse-volatility sizing delivers steady risk-adjusted returns with lower tech beta.
- **Rule:** Monthly, hold each of `META`, `VHT`, and `GLD` with positive 200-day return, weighted by inverse 63-day volatility at a 14% volatility target, holding three-month bills for excluded sleeves.
- **Result:** Sharpe +0.77 and +11.2% a year, against 1/N's +14.0% a year (Sharpe +0.72), from 2004 to 2026, with a drawdown of 21%; candidate.

## Thesis

Combining `META`'s high-growth digital-advertising engine with non-cyclical healthcare (`VHT`) and physical gold (`GLD`) diversifies away single-sector technology and regulatory shocks while maintaining equity-growth participation (`data_through: 2026-12-29`).

## Test and result

Backtested over 5,553 daily periods from 2004-12-02 to 2026-12-29 (`backtests/meta-vht-gld-defensive-triad.json`). Net return reached +11.24% a year at 12.96% volatility (Sharpe +0.766, Sortino +1.108), reducing maximum drawdown from -39.93% to -21.37% at a market beta of +0.32 (up +0.30, down +0.34). Both DSR (0.9998) and StepM passed, earning a **candidate** verdict. After 2015-12-31, Sharpe reached +0.86 against 1/N's +0.75.
