## In brief

- **Claim:** Short-horizon underperformance of `KO` versus `PEP` mean-reverts while `KO` remains in an uptrend (Gatev, Goetzmann and Rouwenhorst, 2006).
- **Rule:** Weekly, hold `KO` at 20% target vol when 21-day `KO` trails `PEP` and 200-day `KO` return is positive; else bills.
- **Result:** +3.62%/yr, Sharpe −0.031, DD −31.1%, DSR 0.408 over 13,732 days; rejected.

## Thesis

`KO` and `PEP` share a +0.533 daily return correlation over 54 years. Direct counterpart to `ko-pep-relative-momentum`, this rule tests whether buying `KO` after 21-day underperformance against `PEP` inside a 200-day uptrend captures pairs mean reversion.

## Result

From `1972-07-05` to `2026-12-23` (13,732 trading days), `ko-pep-cola-pairs-reversion` returned +3.62%/yr at 10.6% volatility (Sharpe −0.031, max drawdown −31.1%, DSR 0.408), finishing last among all ten `KO` rules and far behind buy-and-hold `KO` (+10.70%/yr, Sharpe +0.355, max drawdown −68.4%). Out of sample after 2002, Sharpe was +0.156. It stayed invested 31.5% of days and failed DSR, StepM, and excess-return checks.

## Caveats

- Unlike `XOM` versus `CVX` (where pairs reversion beat momentum over 65 years), `KO` versus `PEP` exhibits fundamental business-model drift (concentrates versus snacks) that breaks short-horizon mean reversion.
- Buying the 21-day laggard inside a weekly long-only rule enters right as relative momentum turns against `KO`.
