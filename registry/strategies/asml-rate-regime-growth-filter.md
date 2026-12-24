## In brief

- **Claim:** Holding `ASML` only when 10-year Treasury yields fall captures long-duration monopoly multiple expansion (Titman, Wei and Xie, 2004).
- **Rule:** Weekly, hold `ASML` at 25% target vol when `DGS10` 63-bar return is negative and `ASML` 126-day return is positive; else bills.
- **Result:** +3.42%/yr, Sharpe +0.141, DD −30.65%, DSR 0.785 over 7,868 days; rejected.

## Thesis

High-multiple capital-equipment monopolies have long cash-flow duration and often de-rate when long-term yields surge. Requiring falling 10-year Treasury yields alongside positive `ASML` momentum tests whether avoiding rising-rate regimes improves risk-adjusted returns.

## Result

From `1995-09-19` to `2026-12-23` (7,868 trading days), `asml-rate-regime-growth-filter` returned +3.42%/yr at 14.08% volatility (Sharpe +0.141, Sortino +0.199, max drawdown −30.65%, DSR 0.785), earning a `rejected` verdict. Across 96 trades (29.4% in market), it severely trailed buy-and-hold `ASML` (+20.47%/yr, Sharpe +0.590) because semiconductor capex booms frequently coincide with rising yields during economic expansions. Post-1996 OOS Sharpe was +0.351 versus +0.658 for buy-and-hold.

## Caveats

- Low time in market (29.4%) and 96 regime switches eroded returns through missed expansion rallies and transaction costs.
- Exposure-null (`p = 0.932`) confirms the falling-yield gate destroyed rather than added risk-adjusted value.
