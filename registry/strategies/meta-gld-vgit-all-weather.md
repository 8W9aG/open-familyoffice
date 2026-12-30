# META, GLD, and VGIT three-pillar all-weather sleeve

## In brief

- **Claim:** Combining `META`, physical gold (`GLD`), and intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing produces high Sharpe with near-zero equity beta.
- **Rule:** Monthly, hold each of `META`, `GLD`, and `VGIT` with positive 200-day return, weighted by inverse 63-day volatility at a 12% volatility target, holding three-month bills for excluded sleeves.
- **Result:** Sharpe +0.82 and +9.8% a year, against 1/N's +13.4% a year (Sharpe +0.67), from 2005 to 2026, with a drawdown of 18%; candidate.

## Thesis

`META` shows near-zero daily correlation with both gold (`GLD`, 0.043) and investment-grade bonds (`AGG`, 0.051; `docs/tickers/META.md`). Equalizing volatility contributions across `META`, `GLD`, and `VGIT` behind a 200-day trend gate should deliver an uncorrelated, low-drawdown all-weather sleeve (`data_through: 2026-12-29`).

## Test and result

Backtested over 5,342 daily periods from 2005-10-04 to 2026-12-29 (`backtests/meta-gld-vgit-all-weather.json`). Net return reached +9.82% a year at 10.32% volatility (Sharpe +0.822 vs 1/N's +0.748, Sortino +1.220), slashing maximum drawdown from -40.98% to -18.39% with an equity market beta of just +0.06 (up +0.05, down +0.07). Both DSR (0.9999) and StepM passed, earning a **candidate** verdict. After 2010-12-31, Sharpe reached +0.95 against 1/N's +0.67.
