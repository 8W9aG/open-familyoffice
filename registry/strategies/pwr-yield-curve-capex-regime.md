## In brief

- **Claim:** Holding `PWR` only when the 10Y-2Y Treasury curve (`T10Y2Y`) is positive avoids late-cycle capex busts (Averch and Johnson, 1962).
- **Rule:** Weekly, hold `PWR` at 25% target vol when `T10Y2Y` is positive and `PWR` 126-day return is positive; else bills.
- **Result:** +3.91%/yr, Sharpe +0.187, DD −68.78%, DSR 0.841 over 7,132 days; rejected.

## Thesis

An uninverted Treasury yield curve historically separates healthy credit-funded infrastructure expansion from late-cycle tightening. Conditioning `PWR` trend exposure on `T10Y2Y > 0` tests whether macro slope filtering avoids contractor busts.

## Result

From `1998-08-18` to `2026-12-23` (7,132 trading days), `pwr-yield-curve-capex-regime` returned +3.91%/yr at 19.07% volatility (Sharpe +0.187, Sortino +0.266, max drawdown −68.78%, DSR 0.841), earning a `rejected` verdict. Across 64 trades (52.9% in market), it lagged buy-and-hold `PWR` (+16.11%/yr, Sharpe +0.509) because `PWR` surged through the prolonged 2022–2024 yield-curve inversion on secular AI-grid spending.

## Caveats

- Excluding inverted-curve periods forced the strategy into Treasury bills during one of `PWR`'s strongest multi-year rallies.
- Exposure-null (`p = 0.958`) confirms no timing value from the slope filter.
