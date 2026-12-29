# AAAU, SPY, and VGIT all-weather stack

## In brief

- **Claim:** Combining `AAAU`, `SPY`, and `VGIT` under trend filtering and inverse-volatility weighting stabilizes returns across growth, inflation, and rate regimes.
- **Rule:** Monthly, hold each of `AAAU`, `SPY`, and `VGIT` with positive 200-day return, inverse-volatility weighted to 10% volatility, else T-bills.
- **Result:** Net +6.46%/yr, Sharpe +0.51, max drawdown -19.8%; candidate.

## Thesis

Grounded in Baur and Lucey (2010), Erb and Harvey (2013), and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Pairing physical gold with US equities and intermediate Treasuries tests a low-turnover three-pillar all-weather allocation that sidesteps nominal-bond bear markets via a 200-day trend gate.

## Result

Over 1993-12-02 to 2026-12-29 (8,324 bars, with `VGIT` and `AAAU` joining at listing), net return was +6.46%/yr at 8.37% volatility (Sharpe +0.513, Sortino +0.708, max drawdown -19.80%) versus +8.06%/yr (Sharpe +0.445, max drawdown -55.40%) for 1/N buy-and-hold. It passed both DSR (0.998) and StepM (`candidate`), lifting Sharpe over 1/N while cutting drawdown by nearly two thirds.
