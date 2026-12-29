# ARCC and TLT floating-rate duration barbell

## In brief

- **Claim:** Pairing floating-rate private credit (`ARCC`) with long-duration Treasuries (`TLT`) hedges recessionary rate cuts and credit drawdowns.
- **Rule:** Monthly, hold each of `ARCC` and `TLT` with positive 200-day return, inverse-volatility weighted to 12% volatility, else T-bills.
- **Result:** Net +3.58%/yr, Sharpe +0.23, max drawdown -22.3%; rejected.

## Thesis

Grounded in Erel, Flanagan, and Weisbach (2024) and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Because `ARCC` carries near-zero bond correlation (`-0.004` with `AGG`), pairing its floating-rate carry with `TLT` tests whether long duration cushions credit crashes across rate cycles.

## Result

Over 2003-06-03 to 2026-12-28 (5,931 bars), net return was +3.58%/yr at 10.38% volatility (Sharpe +0.228, Sortino +0.319, max drawdown -22.28%) versus +6.91%/yr (Sharpe +0.396, max drawdown -45.21%) for 1/N buy-and-hold. Duration whipsaws during the 2022–2024 bond bear market dragged net Sharpe below 1/N, failing DSR and StepM (`rejected`).
