## In brief

- **Claim:** Rotating monthly between European-domiciled `SHEL` and US-domiciled `XOM` captures transatlantic carbon-transition and energy-cycle divergences (Bolton and Kacperczyk, 2023).
- **Rule:** Monthly, hold the stronger of `SHEL` or `XOM` by 126-day return when its 200-day return is positive at 20% target vol; else bills.
- **Result:** +8.54%/yr, Sharpe +0.310, DD −35.99%, DSR 0.994 over 16,141 days; candidate.

## Thesis

European and US integrated oil majors face different climate policies, divestment pressures, and investor clienteles. Selecting the stronger trailing 126-day performer between `SHEL` and `XOM` inside a positive 200-day trend concentrates capital on the favored jurisdiction while stepping into bills during sector-wide bear markets.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `shel-xom-transatlantic-rotation` returned +8.51%/yr at 16.73% volatility (Sharpe +0.309, max drawdown −35.99%, DSR 0.993), earning a `candidate` verdict. It trailed the `1/N` benchmark (+12.43%/yr, Sharpe +0.419, max drawdown −62.57%) on Sharpe and did not pass StepM, but it cut maximum drawdown by 26.6 percentage points while staying invested 73.4% of days. Post-2018 out-of-sample Sharpe reached +0.550.

## Caveats

- Yahoo Finance's `SHEL` series begins on `1984-03-12` and contains pre-1994 splice artifacts, so the 1962–1984 portion holds only `XOM` and bills.
- The strategy fails the exposure-null test (`p = 0.924`), showing that risk-adjusted gains reflect drawdown control rather than timing alpha over `1/N`.
