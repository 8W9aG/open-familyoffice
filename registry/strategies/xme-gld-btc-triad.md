# XME, GLD, and BTC-USD hard-asset risk-parity triad

## In brief

- **Claim:** Pairing `XME`, `GLD`, and `BTC-USD` under trend-filtered inverse-volatility weighting harvests hard-asset convexity at low equity beta.
- **Rule:** Monthly hold tickers with positive 200-day return, weighted by inverse 63-day volatility to a 15% volatility target.
- **Result:** 2005-10-04 to 2026-12-30: +9.61%/yr, 14.04% vol, Sharpe +0.60, max drawdown -33.60%; candidate.

## Thesis

Grounded in Brennan and Schwartz (1985), Cuddington and Jerrett (2008), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). `XME` suffers multi-year super-cycle busts (`-85.94%` from 2008 to 2016) yet correlates lightly with `BTC-USD` (`0.237`) and moderately with `GLD` (`0.340`). Inverse-volatility risk budgeting caps mining and crypto drawdowns while retaining hard-asset upside.

## Evidence

Over 6,645 bars (`2005-10-04` to `2026-12-30`), the strategy returned `+9.61%/yr` with `14.04%` volatility, Sharpe `+0.60`, and max drawdown `-33.60%` against `1/N` buy-and-hold (`+15.87%/yr`, Sharpe `+0.62`, max drawdown `-60.17%`). It passed DSR (`0.997` vs `0.95`) and delivered strong post-2015 out-of-sample performance (`+0.98` Sharpe vs `+0.88` for `1/N` over 4,017 bars). Under FF5 plus momentum, it carried a low market beta of `+0.183 ± 0.018` ($R^2 = 0.132$) and annualized alpha of `+7.15% ± 2.82%`, with mean gross exposure `0.61` (`83.3%` in market). StepM did not reject zero alpha at 10% FWER.

## Next

Monitor `xme-gld-btc-triad` as the highest-Sharpe, highest-alpha hard-asset `candidate` in the `XME` suite.
