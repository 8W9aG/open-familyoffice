# META and VGIT inverse-volatility risk parity

## In brief

- **Claim:** Pairing `META` with intermediate U.S. Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing improves Sharpe over 1/N and keeps equity beta near zero.
- **Rule:** Monthly, hold each of `META` and `VGIT` with positive 200-day return, weighted by inverse 63-day volatility at a 12% volatility target, holding three-month bills for excluded sleeves.
- **Result:** Sharpe +0.69 and +7.4% a year, against 1/N's +12.4% a year (Sharpe +0.63), from 2010 to 2026, with a drawdown of 21%; candidate.

## Thesis

`META` displays a 0.051 daily correlation with investment-grade bonds (`docs/tickers/META.md`). Combining `META` with `VGIT` under inverse-volatility weighting and a 200-day trend filter should protect capital during both equity crashes and bond bear markets (`data_through: 2026-12-29`).

## Test and result

Backtested over 4,084 daily periods from 2010-10-04 to 2026-12-29 (`backtests/meta-vgit-risk-parity.json`). Net return reached +7.44% a year at 9.02% volatility (Sharpe +0.691 vs 1/N's +0.637, Sortino +1.056), cutting maximum drawdown from -52.92% to -20.86% with an equity market beta of +0.11 (up +0.09, down +0.13). Both DSR (0.9973) and StepM passed, earning a **candidate** verdict. After 2015-12-31, Sharpe reached +0.83 against 1/N's +0.66.
