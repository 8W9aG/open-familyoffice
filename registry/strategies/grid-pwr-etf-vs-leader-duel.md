# GRID versus PWR ETF-and-leader duel

## In brief

- **Claim:** Rotating between smart-grid ETF `GRID` and its top pure-play holding `PWR` captures leadership while capping single-stock crash risk (Antonacci, 2014).
- **Rule:** Each month hold the stronger of `GRID` or `PWR` by 126-day return when 200-day return exceeds zero, at 15% target volatility, else T-bills.
- **Result:** +7.99%/yr net, Sharpe +0.46, max drawdown -46.9% versus 1/N Sharpe +0.45 over 1998–2026; candidate.

## Thesis

Quanta Services (`PWR`) is `GRID`'s largest holding at roughly `8.7%` weight (`docs/tickers/GRID.md`). Monthly dual momentum tests whether switching between the 121-stock global basket and its leading U.S. transmission contractor beats static `1/N` exposure.

## Result

Over `7,059` trading days (`1998-12-02` to `2026-12-24`), this duel earned `candidate` status with `+7.99%/yr` net, `14.27%` volatility, a `+0.465` net Sharpe ratio (beating `1/N`'s `+0.430`), and a `-46.89%` drawdown (versus `-97.07%` for `1/N`). It passed DSR (`0.993`) and trading speed (`9%` cost drag), with `+2.51% ± 2.40%` FF5+Mom alpha (`23.6%` $R^2$), while failing StepM and the shared pool (`null p = 0.707`). Over `GRID`'s live era (`2009-11-17` to `2026-12-24`), it returned `+6.54%/yr` at `15.15%` volatility and `-39.10%` drawdown.
