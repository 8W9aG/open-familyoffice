# ROBT versus IWM small-cap automation duel

## In brief

- **Claim:** Rotating between automation vendors (`ROBT`) and broad small-caps (`IWM`) captures cyclical capex leadership (Zhang, 2019; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `ROBT` or `IWM` by 126-day return when 200-day return exceeds zero, at 15% target volatility, else T-bills.
- **Result:** +4.25%/yr net, Sharpe +0.25, max drawdown -25.8% versus 1/N Sharpe +0.41 over 2001–2026; rejected.

## Thesis

`ROBT`'s equal-weighted structure creates a `0.856` daily correlation with `IWM` (`docs/tickers/ROBT.md`). Pairing them tests whether automation vendors deliver distinct momentum leadership from broad U.S. small-caps (`docs/literature/labor-technology-substitution.md`).

## Result

Over `6,471` trading days (`2001-04-03` to `2026-12-24`), the duel failed (`rejected`) at `+4.25%/yr` net, `13.14%` volatility, a `+0.248` net Sharpe ratio (below `1/N`'s `+0.410`), and a `-25.76%` maximum drawdown (versus `-58.76%` for `1/N`). Cost drag stayed low (`5%`), but it missed DSR (`0.896`) and posted `-1.04% ± 1.83%` FF5+momentum alpha ($R^2 = 52.7\%$). High correlation between two lagging equal-weighted/small-cap universes left little diversification to harvest.
