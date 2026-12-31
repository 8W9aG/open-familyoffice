# XME, GLD, and VGIT all-weather risk-parity triad

## In brief

- **Claim:** Pairing `XME`, `GLD`, and `VGIT` under trend-filtered inverse-volatility weighting exploits zero bond correlation for low-beta compounding.
- **Rule:** Monthly hold tickers with positive 200-day return, weighted by inverse 63-day volatility to a 10% volatility target.
- **Result:** 2005-10-04 to 2026-12-30: +3.96%/yr, 8.06% vol, Sharpe +0.30, max drawdown -22.42%; rejected.

## Thesis

Grounded in Fama and French (1988), Cuddington and Jerrett (2008), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Because `XME` correlates at `-0.004` with aggregate bonds (`AGG`), combining it with intermediate Treasuries (`VGIT`) and bullion (`GLD`) under trend-filtered risk parity should suppress drawdowns and equity beta.

## Evidence

Over 5,343 bars (`2005-10-04` to `2026-12-30`), the strategy achieved ultra-low market beta (`+0.083 ± 0.012`, $R^2 = 0.102$) and cut max drawdown from `-60.17%` (`1/N`) to `-22.42%`. However, net return (`+3.96%/yr`, `8.06%` volatility, Sharpe `+0.30`) lagged `1/N` (`+7.26%/yr`, Sharpe `+0.37`), with alpha `+1.52% ± 1.65%` and post-2015 out-of-sample Sharpe `+0.58` (vs `+0.84` for `1/N`). Both DSR (`0.918` vs `0.95`) and StepM failed, yielding `rejected`.

## Next

Keep `xme-gld-vgit-all-weather` rejected: intermediate Treasuries compressed volatility and beta but lacked enough net drift to offset `XME`'s 2008–2016 bust and the 2022 bond shock.
