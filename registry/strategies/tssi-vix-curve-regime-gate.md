# TSSI VIX and yield-curve regime gate

## In brief

- **Claim:** Holding `TSSI` only in low-VIX, positive-yield-curve regimes captures its Condition 1 drift (+0.940%/d) while avoiding Condition 4 losses (-0.477%/d).
- **Rule:** Weekly, hold `TSSI` when 21-day mean `VIXCLS` is below 20 and `T10Y2Y` is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net +2.72%/yr, Sharpe +0.16, max drawdown -34.9%; rejected.

## Thesis

Grounded in Dhaliwal et al. (2016) and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). `TSSI`'s profile shows strong positive mean returns in calm, steep-curve markets and negative mean returns under high volatility and curve inversion.

## Result

Over 2006-01-04 to 2026-12-28 (5,274 bars), net return was +2.72%/yr at 16.94% volatility (Sharpe +0.160, Sortino +0.246, max drawdown -34.87%) versus +0.19%/yr (Sharpe +0.637, max drawdown -99.39%) for buy-and-hold. While it cut max drawdown by 64.5 percentage points, weekly rebalancing across OTC noise failed DSR, StepM, and OOS (+0.270 vs. +0.748 Sharpe; `rejected`).
