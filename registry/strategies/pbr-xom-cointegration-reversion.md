# PBR short-term dislocation reversion against XOM

## In brief

- **Claim:** Short-horizon `PBR` pullbacks relative to `XOM` during crude uptrends mean-revert rather than persist (Gatev et al., 2006; Shleifer and Vishny, 1994).
- **Rule:** Weekly hold `PBR` (25% vol target) when `DCOILWTICO` 126d return > 0 and `PBR` 21d return < `XOM` 21d return; else T-bills.
- **Result:** 2000–2026 (6,563d): -1.75%/yr, Sharpe -0.180, DSR 0.179, max DD -72.1% vs. B&H +9.51%/yr, Sharpe +0.392; rejected.

## Thesis

If short-term political headlines push `PBR` below private supermajor `XOM` while crude oil remains in an uptrend, a relative-value rebound could follow. Conversely, Shleifer and Vishny (1994) predict that state-intervention shocks persist rather than revert.

## Test

Each week the rule holds `PBR` at a 25% annualized volatility target whenever `DCOILWTICO`'s trailing 126-day return is positive and `PBR`'s trailing 21-day return is below `XOM`'s trailing 21-day return; otherwise it holds Treasury bills.

## Findings

This was the worst-performing strategy of all ten (-1.75%/yr, Sharpe -0.180, DSR 0.179, max drawdown -72.1%, `exposure null p = 0.985`). Buying 21-day `PBR` pullbacks relative to `XOM` stepped repeatedly into persistent governance and election selloffs, trailing momentum (`pbr-integrated-majors-spread`, Sharpe +0.260) by 0.440 Sharpe points.
