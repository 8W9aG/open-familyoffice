# GRID versus GLD infrastructure-and-gold barbell

## In brief

- **Claim:** Switching between cyclical grid equities `GRID` and low-correlation gold `GLD` cushions industrial drawdowns (Andonov, Kräussl, and Rauh, 2021; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `GRID` or `GLD` by 126-day return when 200-day return exceeds zero, at 12% target volatility, else T-bills.
- **Result:** +7.99%/yr net, Sharpe +0.57, max drawdown -27.8% versus 1/N Sharpe +0.67 over 2005–2026; candidate.

## Thesis

Infrastructure equities behave like cyclical industrial capex rather than defensive bonds (Andonov, Kräussl, and Rauh, 2021). `GRID` has a `0.145` daily correlation to `GLD` (`docs/tickers/GRID.md`), so monthly dual momentum tests whether gold cushions `GRID` drawdowns without sacrificing inflation-era returns.

## Result

Over `5,340` trading days (`2005-10-04` to `2026-12-24`), this barbell led the ten-strategy suite and earned `candidate` status with `+7.99%/yr` net, `12.16%` volatility, a `+0.573` net Sharpe ratio (versus `+0.653` for `1/N`), and a `-27.76%` drawdown (versus `-29.41%` for `1/N`). It passed DSR (`0.996`) and trading speed (`9%` cost drag), delivering `+4.74% ± 2.44%` FF5+Mom alpha at `12.2%` $R^2$ (`0.18` market beta), though it failed StepM and the shared pool (`null p = 0.584`). Over `GRID`'s live era (`2009-11-17` to `2026-12-24`), it earned `+6.54%/yr` at `12.08%` volatility and `-27.76%` drawdown.
