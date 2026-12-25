# Global oil and energy producers momentum rotation

## In brief

- **Claim:** Cross-sectional momentum across `PBR`, `XOM`, `CVX`, `OXY`, and `DVN` captures energy leadership shifts (Moskowitz and Grinblatt, 1999).
- **Rule:** Weekly hold the top 2 of 5 energy producers with positive 63d returns, inverse-vol weighted (50% cap) at 25% target vol; else T-bills.
- **Result:** 1962–2026 (16,284d): +1.09%/yr, Sharpe -0.114, DSR 0.179, max DD -71.5% vs. 1/N +10.82%/yr, Sharpe +0.353; rejected.

## Thesis

Cross-sectional momentum across integrated supermajors and upstream producers aims to capture cyclical leadership shifts—such as `PBR`'s pre-salt rallies or U.S. shale booms—while controlling portfolio risk through inverse-volatility weighting.

## Test

Each week the rule ranks `PBR`, `XOM`, `CVX`, `OXY`, and `DVN` by trailing 63-day return, holds the top 2 with positive returns (50% cap) weighted inversely by 63-day volatility, and scales to 25% annualized volatility.

## Findings

Weekly 63-day rotation among five highly correlated oil producers churned heavily, incurring 7.37 in cumulative cost drag over 64 years and failing to beat either bills or 1/N buy-and-hold (+1.71%/yr, Sharpe -0.080, DSR 0.260, `exposure null p = 1.000`).
