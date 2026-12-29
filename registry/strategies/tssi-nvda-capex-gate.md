# TSSI upstream AI hardware-cycle gate

## In brief

- **Claim:** Requiring positive 63-day momentum in both `NVDA` and `SMH` shields `TSSI` from upstream AI hardware and semiconductor capex slumps.
- **Rule:** Monthly, hold `TSSI` only when both `NVDA` and `SMH` posted positive 63-day returns, scaled to 20% volatility, else T-bills.
- **Result:** Net +2.04%/yr, Sharpe +0.12, max drawdown -45.0%; rejected.

## Thesis

Grounded in Hertzel et al. (2008), Cohen and Frazzini (2008), and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). Because `TSSI`'s Georgetown lines integrate AI servers, positive upstream GPU and semiconductor momentum should gate healthy demand regimes.

## Result

Over 2006-01-04 to 2026-12-28 (5,274 bars), net return was +2.04%/yr at 18.34% volatility (Sharpe +0.118, Sortino +0.185, max drawdown -44.96%) versus +0.19%/yr (Sharpe +0.637, max drawdown -99.39%) for buy-and-hold. Because `TSSI` spent 2006–2023 as a legacy modular-facilities OTC micro-cap largely unrelated to GPU cycles, the upstream semiconductor gate failed DSR, StepM, and OOS (+0.227 vs. +0.649 Sharpe; `rejected`).
