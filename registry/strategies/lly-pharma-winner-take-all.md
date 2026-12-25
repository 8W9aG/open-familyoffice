## In brief

- **Claim:** Concentrating monthly into the single strongest large-cap pharma peer captures winner-take-all blockbuster patent cycles (Higgins, Kronlund, Park and Pollet, 2020).
- **Rule:** Monthly, hold the top 1 of `LLY`, `JNJ`, `MRK`, `ABBV`, or `PFE` by 126-day return at 18% target vol when its 200-day return is positive, else bills.
- **Result:** +8.26%/yr, Sharpe +0.270, DD −65.55%, DSR 0.985 over 16,142 days; candidate.

## Thesis

Higgins, Kronlund, Park and Pollet (2020) show that pharmaceutical patent cliffs trigger sharp R&D and cash-flow contractions, creating multi-year dispersion across large-cap drug makers. Concentrating into the single strongest peer tests whether winner-take-all selection improves on top-2 pharma rotation (`jnj-pharma-peer-rotation`).

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `lly-pharma-winner-take-all` returned +8.30%/yr at 17.96% volatility (Sharpe +0.272, Sortino +0.396, max drawdown −65.55%, DSR 0.985), earning a `candidate` verdict. It failed StepM, excess-over-benchmark, and maximum-drawdown checks. Across 34 trades (88.9% time in market), single-name concentration worsened drawdown by 12.6 percentage points versus equal-weight buy-and-hold (−65.55% vs. −52.95%) and underperformed both equal weight (Sharpe +0.527) and top-2 `jnj-pharma-peer-rotation` (Sharpe +0.30). Post-2017 out-of-sample Sharpe was +0.835 vs. +1.041.

## Caveats

- Single-name concentration exposes the portfolio to sudden binary clinical-trial and earnings gaps without diversification.
- The five-stock universe is fixed ex-post from today's major US pharmaceutical survivors.
