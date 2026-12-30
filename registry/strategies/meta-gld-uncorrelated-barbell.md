# META and GLD uncorrelated inverse-volatility barbell

## In brief

- **Claim:** Pairing `META` with near-uncorrelated physical gold (`GLD`, correlation 0.043) under trend-filtered inverse-volatility sizing improves Sharpe and compresses equity beta.
- **Rule:** Monthly, hold each of `META` and `GLD` with positive 200-day return, weighted by inverse 63-day volatility at a 15% volatility target, holding three-month bills for excluded sleeves.
- **Result:** Sharpe +0.84 and +13.4% a year, against 1/N's +17.0% a year (Sharpe +0.69), from 2005 to 2026, with a drawdown of 23%; candidate.

## Thesis

`META` compounds rapidly but suffered a 76.74% drawdown in 2021-2022 (`docs/tickers/META.md`). Pairing it with `GLD` — whose daily correlation to `META` is 0.043 — and sizing inversely by 63-day volatility behind a 200-day trend filter should raise Sharpe over 1/N while keeping equity market beta low (`data_through: 2026-12-29`).

## Test and result

Backtested over 5,342 daily periods from 2005-10-04 to 2026-12-29 (`backtests/meta-gld-uncorrelated-barbell.json`), with `GLD` active from 2005 and `META` joining in 2012. Net return reached +13.42% a year at 14.61% volatility (Sharpe +0.837 vs 1/N's +0.762, Sortino +1.228), cutting maximum drawdown from -51.87% to -22.84% at a market beta of +0.17 (up +0.15, down +0.19). Both DSR (0.9999) and StepM passed, earning a **candidate** verdict. After 2015-12-31, Sharpe reached +0.93 against 1/N's +0.70.
