# ARCC versus BKLN floating-rate credit switch

## In brief

- **Claim:** Switching between leveraged BDC equity (`ARCC`) and unlevered senior bank loans (`BKLN`) preserves floating-rate carry while muting crashes.
- **Rule:** Monthly, hold the top 1 of `ARCC` and `BKLN` by 126-day return when 200-day return is positive, scaled to 12% volatility, else T-bills.
- **Result:** Net +3.40%/yr, Sharpe +0.23, max drawdown -23.3%; rejected.

## Thesis

Grounded in Davydiuk, Marchuk, and Rosen (2024), Erel, Flanagan, and Weisbach (2024), and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Both `ARCC` and `BKLN` hold floating-rate corporate loans, so rotating between them tests whether stepping down the capital structure during stress improves risk-adjusted carry.

## Result

Over 2005-08-02 to 2026-12-28 (5,385 bars), net return was +3.40%/yr at 9.37% volatility (Sharpe +0.228, Sortino +0.313, max drawdown -23.27%) versus +7.37%/yr (Sharpe +0.342, max drawdown -80.18%) for 1/N buy-and-hold. Drawdown fell sharply, but high correlation during credit panics left net Sharpe below 1/N, failing DSR and StepM (`rejected`).
