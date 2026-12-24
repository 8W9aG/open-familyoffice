## In brief

- **Claim:** Holding `PWR` only when 10-year Treasury yields fall captures wider utility rate-base financing spreads (Averch and Johnson, 1962).
- **Rule:** Weekly, hold `PWR` at 25% target vol when `DGS10` 63-bar return is negative and `PWR` 126-day return is positive; else bills.
- **Result:** +3.06%/yr, Sharpe +0.138, DD −58.28%, DSR 0.768 over 7,132 days; rejected.

## Thesis

Under Averch-Johnson regulation, lower borrowing costs widen the spread between allowed utility returns and financing costs, encouraging transmission capital budgets. Requiring falling 10-year Treasury yields alongside positive `PWR` trend tests whether rate tailwinds improve risk-adjusted returns.

## Result

From `1998-08-18` to `2026-12-23` (7,132 trading days), `pwr-rate-regime-grid-filter` returned +3.06%/yr at 13.90% volatility (Sharpe +0.138, Sortino +0.200, max drawdown −58.28%, DSR 0.768), earning a `rejected` verdict. Across 89 trades (28.5% in market), it severely lagged buy-and-hold `PWR` (+16.11%/yr, Sharpe +0.509) because real-economy grid expansions frequently coincide with rising long-term yields.

## Caveats

- Sitting in bills 71.5% of the time missed the 2021–2026 inflationary electrification boom.
- Exposure-null (`p = 0.871`) confirms the falling-yield gate destroyed rather than added risk-adjusted return.
