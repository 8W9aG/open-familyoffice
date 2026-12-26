## In brief

- **Claim:** Switching monthly between `IBKR` and `TLT` exploits the deposits channel (-0.74 AGG beta), holding `IBKR` in rising-rate regimes and `TLT` in easing cycles (Drechsler, Savov and Schnabl, 2017).
- **Rule:** Monthly, hold the stronger of `IBKR` or `TLT` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +8.47%/yr, Sharpe +0.465, DD -38.86%, DSR 0.988 over 5,930 days; candidate.

## Thesis

`IBKR` carries a −0.74 beta to `AGG` because Federal Reserve rate hikes widen brokerage net interest spreads while pressuring long-duration Treasuries. Monthly dual momentum tests whether switching between `IBKR` and `TLT` outperforms a static 50/50 rate-cycle barbell.

## Result

From `2003-06-03` to `2026-12-24` (5,930 trading days), `ibkr-tlt-rate-regime-switch` returned +8.47%/yr at 16.87% volatility (Sharpe +0.465, Sortino +0.673, max drawdown −38.86%, DSR 0.988), earning a `candidate` verdict. Across 21 trades (81.0% time in market), it matched `1/N` on annual return (+8.47% vs +8.31%) and Sharpe (+0.465 vs +0.470; post-2013 OOS +0.830 vs +0.837), but suffered a deeper drawdown (−38.86% vs −32.17%) because static `1/N` continuously harvested the negative bond correlation.

## Caveats

- Static `1/N` of `IBKR` and `TLT` achieved a smaller drawdown (−32.17%) than active switching (−38.86%).
- Fails StepM, `excess after costs and tax`, and exposure null (`p = 0.082`).
