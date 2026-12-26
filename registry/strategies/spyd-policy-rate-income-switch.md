## In brief

- **Claim:** Rotating into `SPYD` when short-term Treasury bill yields (`DTB3`) fall below their trailing median captures the reaching-for-income effect (Daniel, Garlappi, and Xiao, 2021).
- **Rule:** Weekly, hold `SPYD` when the 21-day mean of `fred.DTB3` is at or below its 252-day median, and hold `SPY` otherwise.
- **Result:** +9.03%/yr, Sharpe +0.454, DD −46.52%, DSR 0.935 over 2,807 days; rejected.

## Thesis

Daniel, Garlappi, and Xiao (2021) argue that falling policy rates push income-focused households out of safe bills and into high-dividend equities. Holding `SPYD` when `DTB3` sits at or below its 252-day median and `SPY` when short rates climb tests that mechanism directly at zero cash drag.

## Result

From `2015-10-27` to `2026-12-24` (2,807 trading days), `spyd-policy-rate-income-switch` returned +9.03%/yr at 19.73% volatility (Sharpe +0.454, Sortino +0.629, max drawdown −46.52%, DSR 0.935), earning a `rejected` verdict. It trailed equal-weight `{SPYD, SPY}` on return (+9.03% vs. +10.88%/yr), Sharpe (+0.454 vs. +0.610), and drawdown (−46.52% vs. −40.28%).

## Caveats

- Emergency Fed cuts during recessions push `DTB3` below its 252-day median right as `SPYD`'s REIT and cyclical-value holdings suffer their sharpest drawdowns, locking the rule into the −46.52% Covid crash.
- `SPYD` is not a UK HMRC reporting fund, so weekly switches realize offshore income gains for UK taxable investors.
