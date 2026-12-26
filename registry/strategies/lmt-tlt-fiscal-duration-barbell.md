## In brief

- **Claim:** Switching monthly between `LMT` and long Treasuries (`TLT`) harvests opposing fiscal-deficit and rate-cycle sensitivities (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LMT` or `TLT` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.26 against +0.27 for 1/N from 1962 to 2026, with a drawdown of 48% against 95%; candidate.

## Thesis

`LMT` carries a slight negative correlation to investment-grade bonds (−0.043 with `AGG`) because defense buildups and fiscal deficits often coincide with rising long-term yields that hurt `TLT`. Monthly dual momentum tests whether switching between defense equity and long duration improves risk-adjusted returns.

## Result

From `1962-11-02` to `2026-12-24` (16,141 trading days), `lmt-tlt-fiscal-duration-barbell` returned +7.48%/yr at 13.36% volatility (Sharpe +0.263, max drawdown −48.50%, DSR 0.983), earning a `candidate` verdict but failing StepM. Although it halved `1/N`'s maximum drawdown (−48.50% vs −95.31%), it trailed `1/N` on annual return (+7.48% vs +8.83%), full-sample Sharpe (+0.263 vs +0.268), and post-2013 OOS Sharpe (+0.460 vs +0.661).

## Caveats

- Pre-2002 history reflects `LMT` trend filtering before `TLT` launched.
- Fails StepM, `after the source`, and `excess after costs and tax`; rate whipsaws in 2020–2024 hurt switching into `TLT`.
