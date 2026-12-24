## In brief

- **Claim:** Wafer-fab equipment bellwethers (`AMAT`, `LRCX`) confirm upstream semiconductor capex demand before chip downturns (Glosten et al., 2021; Irwin and Klenow, 1994).
- **Rule:** Weekly, hold `SMH` at 20% target vol when both `AMAT` and `LRCX` have positive 63-day returns; else bills.
- **Result:** +5.35%/yr, Sharpe +0.329, DD −29.84%, DSR 0.954 over 6,613 days; candidate.

## Thesis

Foundries order deposition and etch tools from `AMAT` and `LRCX` ahead of wafer production, giving those equipment makers the highest daily correlations with `SMH` (+0.869 and +0.838). Requiring both equipment leaders to show positive 63-day momentum tests whether upstream capex confirmation protects `SMH` from inventory busts.

## Result

From `2000-09-06` to `2026-12-23` (6,613 trading days), `smh-equipment-capex-lead` returned +5.35%/yr at 14.28% volatility (Sharpe +0.329, Sortino +0.464, max drawdown −29.84%, DSR 0.954), earning a `candidate` verdict. It delivered the tightest drawdown of any single-ticker `SMH` rule, cutting 54.8 percentage points off buy-and-hold (−29.84% vs. −84.63%), and beat buy-and-hold pre-2013 (+0.112 vs. +0.035), while invested 52.5% of days across 86 trades.

## Caveats

- Full-sample Sharpe (+0.329) and post-2013 Sharpe (+0.790) trailed buy-and-hold (+0.401 and +1.033) because two-stock confirmation exits early during choppy bull runs.
- Weekly turnover (86 trades) adds spread and tax drag relative to monthly rotations.
