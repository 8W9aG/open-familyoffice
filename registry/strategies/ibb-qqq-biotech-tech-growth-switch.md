## In brief

- **Claim:** Monthly momentum switching between `IBB` and `QQQ` rotates between biotechnology and large-cap Nasdaq growth (Moskowitz, Ooi and Pedersen, 2012).
- **Rule:** Monthly, hold the stronger of `IBB` or `QQQ` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +4.93%/yr, Sharpe +0.283, DD −33.56%, DSR 0.929 over 6,785 days; rejected.

## Thesis

`IBB` and `QQQ` share a +0.701 daily correlation yet experience staggered multi-year cycles, notably during 2011–2015 and 2021–2023. Switching monthly between them under a 200-day trend gate tests whether cross-sector momentum avoids prolonged biotech dead zones.

## Result

From `2000-01-04` to `2026-12-24` (6,785 trading days), `ibb-qqq-biotech-tech-growth-switch` returned +4.93%/yr at 14.66% volatility (Sharpe +0.283, Sortino +0.389, max drawdown −33.56%, DSR 0.929), receiving a `rejected` verdict because DSR fell below 0.95 and StepM failed. Across 18 trades (79.3% time in market), it slashed maximum drawdown by 47.8 percentage points versus equal-weight `{IBB, QQQ}` (−33.56% vs. −81.33%), but trailed on post-2009 out-of-sample Sharpe (+0.624 vs. +0.893).

## Caveats

- Before `IBB` launched in February 2001, the rule traded `QQQ` or Treasury bills alone during the 2000 tech crash.
- Volatility targeting to 15% clipped upside during strong post-2010 `QQQ` trends while leaving Sharpe below the DSR gate.
