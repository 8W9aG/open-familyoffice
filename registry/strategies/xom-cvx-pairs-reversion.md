## In brief

- **Claim:** Short-horizon 21-day underperformance of `XOM` against integrated peer `CVX` mean-reverts inside an uptrend (Gatev et al., 2006).
- **Rule:** Weekly, hold `XOM` at 20% target vol when 21-day `XOM` return trails `CVX` and 200-day `XOM` return is positive; else bills.
- **Result:** +5.08%/yr, Sharpe +0.093, DD −44.3%, DSR 0.773 over 16,149 days; rejected.

## Thesis

Gatev, Goetzmann, and Rouwenhorst (2006) show that closely linked industry peers exhibit short-horizon relative mean reversion. Because `XOM` and `CVX` share a 0.704 full-sample correlation since 1962, buying `XOM` after 21-day laggard weeks inside a positive 200-day trend tests whether supermajor pair reversion survives costs over 65 years.

## Result

From `1962-10-23` to `2026-12-23` (16,149 trading days), `xom-cvx-pairs-reversion` returned +5.08%/yr at 10.4% volatility (Sharpe +0.093, max drawdown −44.3%, DSR 0.773), beating `xom-cvx-supermajor-momentum` (Sharpe −0.056) by 0.149 Sharpe but trailing buy-and-hold `XOM` (+11.60%/yr, Sharpe +0.409). Out of sample after 2002, Sharpe was +0.277 versus +0.517 for buy-and-hold. It held `XOM` 32.5% of days across 325 trades and failed DSR, StepM, excess-return, and trading-speed checks.

## Caveats

- Even though mean reversion beat relative momentum between the two supermajors, high turnover (325 trades) and 67.5% time in bills left net Sharpe far below passive `XOM`.
- A long-only rule cannot capture the short `CVX` leg of a classic dollar-neutral pairs trade.
