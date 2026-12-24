## In brief

- **Claim:** Monthly momentum switching between `SCHD` and `QQQ` captures multi-year shifts in investor dividend catering (Baker and Wurgler, 2004).
- **Rule:** Monthly, hold the stronger of `SCHD` or `QQQ` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +6.52%/yr, Sharpe +0.411, DD −25.40%, DSR 0.984, StepM pass over 6,785 days; candidate.

## Thesis

Baker and Wurgler (2004) show that investor demand for dividend payers swings between multi-year growth booms and defensive dividend regimes. Rotating monthly between `SCHD` and `QQQ` under a 200-day trend gate tests whether style momentum beats a static split.

## Result

From `2000-01-04` to `2026-12-24` (6,785 trading days), `schd-qqq-dividend-catering-switch` returned +6.52%/yr at 13.73% volatility (Sharpe +0.411, Sortino +0.566, max drawdown −25.40%, DSR 0.984), earning a `candidate` verdict and passing StepM on alpha. It beat equal-weight `{SCHD, QQQ}` on Sharpe (+0.411 vs. +0.317), beat it out of sample after 2000 (+0.597 vs. +0.527), and cut max drawdown by 57.6 percentage points (−25.40% vs. −82.96%) across 19 trades while invested 76.3% of days.

## Caveats

- Before `SCHD` listed in October 2011, the rule held `QQQ` or Treasury bills alone, including the 2000–2002 dot-com bust.
- Realised gains on `SCHD` incur UK offshore income tax, widening the gap between pre-tax and net returns.
