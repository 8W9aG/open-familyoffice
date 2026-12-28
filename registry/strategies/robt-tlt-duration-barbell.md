# ROBT versus TLT duration barbell

## In brief

- **Claim:** Switching between `ROBT` and long Treasuries (`TLT`) hedges growth drawdowns via `-0.054` full-sample correlation (Gârleanu et al., 2012; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `ROBT` or `TLT` by 126-day return when 200-day return exceeds zero, at 12% target volatility, else T-bills.
- **Result:** +0.90%/yr net, Sharpe -0.04, max drawdown -30.2% versus 1/N Sharpe +0.24 over 2003–2026; rejected.

## Thesis

`ROBT` and `TLT` show `-0.054` full-sample daily correlation (`docs/tickers/ROBT.md`). Testing a monthly dual-momentum barbell checks whether long-duration bonds offset thematic equity drawdowns or fail alongside growth stocks during rate-hike shocks.

## Result

Over `5,930` trading days (`2003-06-03` to `2026-12-24`), the barbell failed (`rejected`) with `+0.90%/yr` net, `9.90%` volatility, a `-0.041` net Sharpe ratio (below `1/N`'s `+0.244`), and a `-30.24%` maximum drawdown. It missed DSR (`0.420`) and posted `+0.56% ± 1.92%` FF5+momentum alpha ($R^2 = 6.3\%$). Over `ROBT`'s live era (`2018–2026`), both long-duration assets suffered during the 2022–2026 rate regime, leaving the barbell at `+0.15%/yr` with a `-27.4%` drawdown.
