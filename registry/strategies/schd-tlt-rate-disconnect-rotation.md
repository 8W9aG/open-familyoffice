## In brief

- **Claim:** Monthly momentum switching between `SCHD` and `TLT` captures rate-driven flows between dividend equities and long Treasuries (Hartzmark and Solomon, 2019).
- **Rule:** Monthly, hold the stronger of `SCHD` or `TLT` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +4.13%/yr, Sharpe +0.254, DD −27.65%, DSR 0.891 over 5,930 days; rejected.

## Thesis

Hartzmark and Solomon (2019) argue that investors treat dividend stocks as fixed-income substitutes across rate cycles. Switching monthly between `SCHD` and `TLT` under a 200-day trend gate tests whether rotating between quality dividends and long duration beats a 50/50 split.

## Result

From `2003-06-03` to `2026-12-24` (5,930 trading days), `schd-tlt-rate-disconnect-rotation` returned +4.13%/yr at 11.40% volatility (Sharpe +0.254, Sortino +0.359, max drawdown −27.65%, DSR 0.891), earning a `rejected` verdict. It trailed equal-weight `{SCHD, TLT}` on return (+4.13% vs. +6.57%/yr), Sharpe (+0.254 vs. +0.481), and post-2015 out-of-sample Sharpe (+0.348 vs. +0.848) across 23 trades while invested 75.3% of days.

## Caveats

- Long Treasuries (`TLT`) suffered a historic multi-year drawdown after 2020 and flipped to positive correlation (+0.201) with `SCHD` in 2026.
- Neither `SCHD` nor `TLT` is a UK HMRC reporting fund, compounding tax drag on every rotation.
