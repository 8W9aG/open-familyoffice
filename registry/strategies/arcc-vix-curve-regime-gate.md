# ARCC VIX and yield-curve regime gate

## In brief

- **Claim:** Holding `ARCC` only during low-VIX, upward-sloping Treasury-curve regimes avoids middle-market credit crashes.
- **Rule:** Weekly, hold `ARCC` when 21-day mean `VIXCLS` is below 22 and `T10Y2Y` is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +0.20%/yr, Sharpe -0.09, max drawdown -38.8%; rejected.

## Thesis

Grounded in Chernenko, Erel, and Prilmeier (2022) and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). `ARCC` averaged `+0.121%/d` at `1.174%` daily standard deviation in Condition 1 (low VIX, positive slope) versus `-0.794%/d` in Condition 3 and `4.582%` daily standard deviation in Condition 4, motivating a macro regime filter.

## Result

Over 2005-01-11 to 2026-12-28 (5,525 bars), net return was +0.20%/yr at 11.54% volatility (Sharpe -0.087, Sortino -0.119, max drawdown -38.85%) versus +9.30%/yr (Sharpe +0.400, max drawdown -80.18%) for `ARCC` buy-and-hold. Sitting in T-bills during the 2022–2024 inverted yield curve forfeited high floating-rate BDC carry, failing both DSR and StepM (`rejected`).
