# ROBT steep yield-curve trend

## In brief

- **Claim:** Long-duration AI and robotics equities need a positively sloped yield curve to avoid valuation resets (Estrella and Mishkin, 1998).
- **Rule:** Each month hold `ROBT` at a 15% volatility target when `T10Y2Y > 0` and trailing 200-day return exceeds zero, else hold T-bills.
- **Result:** +4.22%/yr net, Sharpe +0.17, max drawdown -20.4% versus buy-and-hold Sharpe +0.41 over 2019–2026; rejected.

## Thesis

`ROBT` holds long-duration growth stocks that suffered a `-34.94%` drop during 2022 monetary tightening (`docs/tickers/ROBT.md`). Requiring a steep yield curve (`T10Y2Y > 0`) tests whether macro rate gating protects capital.

## Result

Over `2,006` trading days (`2019-01-03` to `2026-12-24`), the rule achieved the tightest drawdown of all ten strategies (`-20.42%` vs. `-44.49%` buy-and-hold) and kept cost drag to `10%` of gross Sharpe. It still failed (`rejected`) with `+4.22%/yr` net, `11.68%` volatility, `+0.168` net Sharpe, `0.682` DSR, and `-0.72% ± 3.69%` FF5+momentum alpha ($R^2 = 32.5\%$). Sitting in T-bills during the 2023 inverted-curve AI rally forfeited too much upside.
