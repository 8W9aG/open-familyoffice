## In brief

- **Claim:** Positive quarterly standardized unexpected earnings (`earnings(sue)`) predict post-earnings drift in `XOM` (Bernard and Thomas, 1989).
- **Rule:** Daily, hold `XOM` at 20% target vol whenever latest point-in-time `earnings(sue)` from `sec-edgar` and `sec-xbrl` is positive; else bills.
- **Result:** +8.29%/yr, Sharpe +0.419, DD −13.1%, DSR 0.859 over 1,666 days; rejected.

## Thesis

Bernard and Thomas (1989) document post-earnings announcement drift after positive standardized unexpected earnings (SUE). Applying the point-in-time `earnings(sue)` signal from `sec-edgar` Form 8-K Item 2.02 releases and `sec-xbrl` quarterly diluted EPS filings to `XOM` alone tests whether earnings surprises predict continuation in a single mega-cap energy stock.

## Result

From `2020-05-08` to `2026-12-23` (1,666 trading days), `xom-earnings-surprise-drift` posted the highest Sharpe (+0.419, +8.29%/yr at 12.8% volatility) and smallest drawdown (−13.1%) among all ten `XOM` strategies, yet still failed with DSR 0.859 and trailed buy-and-hold `XOM` (+25.92%/yr, Sharpe +0.813, max drawdown −41.4%). It stayed invested 39.7% of days across only 3 trades and failed DSR, StepM, crisis-window, and excess-return checks.

## Caveats

- Because point-in-time `sec-edgar` Item 2.02 bars paired with `sec-xbrl` EPS start in 2020 for `XOM`, the test spans only 6.6 years and 3 distinct holding stretches.
- The post-earnings drift anomaly works better cross-sectionally across the S&P 100 (`pead-sp100-sue`, candidate, Sharpe +0.68) than as a single-name timing switch on `XOM`.
