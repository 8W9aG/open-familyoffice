# ARCC BDC peer cross-sectional momentum

## In brief

- **Claim:** Rotating across `ARCC`, `GBDC`, and `HTGC` captures BDC credit-niche leadership while stepping aside in sector downturns.
- **Rule:** Monthly, hold the top 1 of `ARCC`, `GBDC`, and `HTGC` by 126-day return when 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +1.43%/yr, Sharpe +0.04, max drawdown -38.8%; rejected.

## Thesis

Grounded in Antonacci (2014), Davydiuk, Marchuk, and Rosen (2024), and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Selecting among middle-market direct lenders (`ARCC`, `GBDC`) and venture-debt lending (`HTGC`) tests whether cross-sectional momentum adds value inside the listed BDC peer group.

## Result

Over 2005-08-02 to 2026-12-28 (5,385 bars), net return was +1.43%/yr at 13.25% volatility (Sharpe +0.039, Sortino +0.052, max drawdown -38.82%) versus +8.93%/yr (Sharpe +0.391, max drawdown -74.66%) for 1/N buy-and-hold. Peer rotation suffered high turnover and common-factor drawdowns, failing both DSR and StepM (`rejected`).
