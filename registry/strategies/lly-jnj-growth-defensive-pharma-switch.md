## In brief

- **Claim:** Monthly momentum switching between `LLY` and `JNJ` rotates between concentrated R&D growth and diversified healthcare defense (Thakor et al., 2017).
- **Rule:** Monthly, hold the stronger of `LLY` or `JNJ` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +9.28%/yr, Sharpe +0.356, DD −46.90%, DSR 0.998 over 16,142 days; candidate.

## Thesis

Eli Lilly earns two-thirds of revenue from incretin medicines and faces patent-cliff concentration risk (Higgins et al., 2020), whereas Johnson & Johnson is a lower-volatility diversified bellwether. Over six decades of overlapping history, monthly relative-strength switching tests whether alternating between growth and defensive pharma preserves capital when one franchise lags.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `lly-jnj-growth-defensive-pharma-switch` returned +9.28%/yr at 14.82% volatility (Sharpe +0.356, Sortino +0.525, max drawdown −46.90%, DSR 0.998), earning a `candidate` verdict and the highest annualized return of the ten `LLY` rules. It failed StepM and excess-over-benchmark checks. Across 46 trades (82.3% time in market), it compressed drawdown by 5.7 percentage points versus equal-weight `{LLY, JNJ}` (−46.90% vs. −52.63%) while trailing its full-sample Sharpe (+0.356 vs. +0.550). Post-2015 out-of-sample Sharpe beat equal weight (+1.134 vs. +1.102).

## Caveats

- Before `LLY` entered the store in June 1972, the strategy held `JNJ` or three-month Treasury bills alone.
- Both tickers are long-lived S&P 100 survivors, so the 64-year span benefits from ex-post survivorship.
