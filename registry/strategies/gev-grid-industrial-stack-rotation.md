## In brief

- **Claim:** Holding the top two industrial electrification leaders across `{GEV, PWR, CAT, EMR}` diversifies single-stock capex risk while preserving backlog-driven upside (Rajgopal, Shevlin and Venkatachalam, 2003).
- **Rule:** Monthly, hold the top 2 of `{GEV, PWR, CAT, EMR}` by 126-day return when their 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +8.45%/yr, Sharpe +0.277, DD -51.26%, DSR 0.987 over 16,142 days; candidate.

## Thesis

Single-stock bets on `GEV` carry 54.31% volatility and 41.67% drawdown risk. Rotating across a four-name physical electrification stack—turbines and HVDC (`GEV`), grid EPC (`PWR`), backup generation (`CAT`), and industrial automation (`EMR`)—tests whether multi-name momentum improves risk-adjusted returns over equal weight.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `gev-grid-industrial-stack-rotation` returned +8.45%/yr at 18.33% volatility (Sharpe +0.277, Sortino +0.397, max drawdown −51.26%, DSR 0.987), earning a `candidate` verdict. Across 41 trades (80.6% time in market), it trimmed `1/N`'s −68.28% drawdown by 17.0 percentage points while trailing `1/N` Sharpe (+0.277 vs +0.433; post-1999 OOS +0.608 vs +0.674).

## Caveats

- Slightly breaches the 50% drawdown cap (−51.26%) and fails StepM and exposure null (`p = 0.995`).
- Constituents enter asynchronously (`CAT` and `EMR` 1962, `PWR` 1998, `GEV` 2024).
