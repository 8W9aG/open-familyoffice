## In brief

- **Claim:** Cross-sectional industry momentum captures capital rotation across U.S. gas midstream and energy majors (Moskowitz and Grinblatt, 1999).
- **Rule:** Monthly, hold top 2 of `{LNG, WMB, KMI, XOM, CVX, COP}` with positive 126-day return at 20% target vol; else bills.
- **Result:** +9.13%/yr, Sharpe +0.320, DD −38.2%, DSR 0.995 over 16,206 days; candidate.

## Thesis

Moskowitz and Grinblatt (1999) show that industry momentum drives equity persistence. Across the hydrocarbon value chain, profits rotate between integrated oil majors, gas pipelines, and LNG exporters as regional spreads shift. Selecting the top two names with positive 126-day momentum captures those multi-quarter leadership cycles while capping portfolio volatility at 20%.

## Result

From `1962-08-02` to `2026-12-23` (16,206 trading days), `lng-energy-infrastructure-rotation` earned +9.16%/yr at 17.3% volatility (Sharpe +0.321, Sortino +0.46, max drawdown −38.3%, DSR 0.995). Out-of-sample post-1995 Sharpe jumped to +0.602. Equal-weight buy-and-hold returned +12.80%/yr at 24.3% volatility (Sharpe +0.430, max drawdown −64.9%). The rotation cut drawdown by 26.6 percentage points.

## Caveats

- Before 1994, `LNG` was not yet listed, so early decades reflect only the older energy majors and `WMB`.
- The strategy fails StepM and excess-Sharpe tests against the equal-weight six-stock benchmark.
