## In brief

- **Claim:** Holding `SCHD` only during positive yield-curve expansions avoids inverted-curve tightening drawdowns (Harvey, 1988).
- **Rule:** Weekly, hold `SCHD` at 15% target vol when its 200-day return is positive and `T10Y2Y` is above zero, else bills.
- **Result:** +6.32%/yr, Sharpe +0.485, DD −22.18%, DSR 0.967 over 3,612 days; candidate.

## Thesis

An inverted Treasury curve (`T10Y2Y` below zero) signals restrictive monetary policy and tightening credit. Gating `SCHD` by both its 200-day trend and a positive 10-year minus 2-year spread tests whether stepping into Treasury bills during inversions improves risk-adjusted returns.

## Result

From `2012-08-14` to `2026-12-24` (3,612 trading days), `schd-yield-curve-defensive-filter` returned +6.32%/yr at 10.21% volatility (Sharpe +0.485, Sortino +0.657, max drawdown −22.18%, DSR 0.967), earning a `candidate` verdict while missing StepM. It was the only single-ticker `SCHD` filter to clear the DSR threshold, cutting max drawdown by 11.2 percentage points versus buy-and-hold (−22.18% vs. −33.37%) across 24 trades while invested 68.6% of days.

## Caveats

- Buy-and-hold `SCHD` compounded faster (+12.48%/yr, Sharpe +0.799) because it stayed invested through the 2022–2024 curve inversion without realizing UK offshore income gains.
- The entire `SCHD` sample sits after Harvey's 1987 sample end.
