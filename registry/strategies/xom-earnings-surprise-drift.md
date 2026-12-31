## In brief

- **Claim:** Positive quarterly standardized unexpected earnings (`earnings(sue)`) predict post-earnings drift in `XOM` (Bernard and Thomas, 1989).
- **Rule:** Daily, hold `XOM` at 20% target vol whenever latest point-in-time `earnings(sue)` from `sec-edgar` and `sec-xbrl` is positive; else bills.
- **Result:** +3.29%/yr, Sharpe +0.175, DD −24.5%, DSR 0.748 over 3,680 days; rejected.

## Thesis

Bernard and Thomas (1989) document post-earnings announcement drift after positive standardized unexpected earnings (SUE). Applying the point-in-time `earnings(sue)` signal from `sec-edgar` Form 8-K Item 2.02 releases and `sec-xbrl` quarterly diluted EPS filings to `XOM` alone tests whether earnings surprises predict continuation in a single mega-cap energy stock.

## Result

The numbers in this section are from the first run. The note of 2026-12-31 below has the current ones.

From `2020-05-08` to `2026-12-23` (1,666 trading days), `xom-earnings-surprise-drift` posted the highest Sharpe (+0.419, +8.29%/yr at 12.8% volatility) and smallest drawdown (−13.1%) among all ten `XOM` strategies, yet still failed with DSR 0.859 and trailed buy-and-hold `XOM` (+25.92%/yr, Sharpe +0.813, max drawdown −41.4%). It stayed invested 39.7% of days across only 3 trades and failed DSR, StepM, crisis-window, and excess-return checks.

## Caveats

- Because point-in-time `sec-edgar` Item 2.02 bars paired with `sec-xbrl` EPS start in 2020 for `XOM`, the test spans only 6.6 years and 3 distinct holding stretches.
- The post-earnings drift anomaly works better cross-sectionally across the S&P 100 (`pead-sp100-sue`, candidate, Sharpe +0.68) than as a single-name timing switch on `XOM`.

## Note, 2026-12-31: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings, so the test started in May 2020. Now it holds each release since 2004, and the test starts on 2012-05-07. The run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone make the change.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods | 1,666 | 3,680 |
| Return a year, net | +8.29% | +3.29% |
| Sharpe ratio, net | +0.419 | +0.175 |
| Sharpe ratio of `XOM` held | +0.813 | +0.362 |
| Maximum drawdown | −13.1% | −24.5% |
| Deflated Sharpe ratio | 0.859 | 0.748 |

The added years are worse for the rule, so the evidence against it is stronger. The first caveat above, that the test starts in 2020, no longer holds.
