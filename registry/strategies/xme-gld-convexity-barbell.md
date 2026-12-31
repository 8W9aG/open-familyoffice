# XME and GLD miners-versus-bullion convexity barbell

## In brief

- **Claim:** Continuous inverse-volatility trend weighting between `XME` and `GLD` captures mining convexity while capping super-cycle drawdowns at low equity beta.
- **Rule:** Monthly hold `XME` and `GLD` when 200-day return is positive, inverse-63-day-vol weighted to a 12% target.
- **Result:** 2005-10-04 to 2026-12-30: +5.58%/yr, 11.36% vol, Sharpe +0.38, max drawdown -36.87%; candidate.

## Thesis

Grounded in Brennan and Schwartz (1985), Tufano (1998), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Because `XME` carries `38.23%` volatility and a `0.340` daily correlation with `GLD`, inverse-volatility weighting naturally sizes leveraged miners as a smaller convex satellite around physical bullion.

## Evidence

Over 5,343 bars (`2005-10-04` to `2026-12-30`), the strategy earned `+5.58%/yr` with `11.36%` volatility, Sharpe `+0.38`, and max drawdown `-36.87%`, matching `1/N` Sharpe (`+8.21%/yr`, Sharpe `+0.38`) while cutting max drawdown nearly in half (`-65.32%`). It passed DSR (`0.959` vs `0.95`) with post-2015 out-of-sample Sharpe `+0.73` (vs `+0.83` for `1/N`). Under FF5 plus momentum, market beta was `+0.148 ± 0.015` ($R^2 = 0.129$) with `+2.78% ± 2.26%` alpha and mean gross exposure `0.53` (`80.6%` in market). Notably, this continuous risk-budgeted barbell passed while binary switching on the exact same two tickers (`xme-gld-dual-momentum`) failed.

## Next

Retain `xme-gld-convexity-barbell` as a pure precious-and-industrial-metals low-beta `candidate`.
