# TSSI data-center power and silicon rotation

## In brief

- **Claim:** Rotating across `TSSI`, `PWR`, `GRID`, and `SMH` captures physical AI data-center bottlenecks across power, grid, silicon, and rack integration.
- **Rule:** Monthly, hold the top two by 126-day return when 200-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net +12.46%/yr, Sharpe +0.62, max drawdown -59.3%; candidate.

## Thesis

Grounded in Antonacci (2014) and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). Combining rack-integration supplier `TSSI` with grid engineering (`PWR`, `GRID`) and semiconductors (`SMH`) tests cross-sectional rotation across physical AI infrastructure constraints.

## Result

Over 1998-12-02 to 2026-12-28 (7,060 bars), net return was +12.46%/yr at 18.71% volatility (Sharpe +0.622, Sortino +0.931, max drawdown -59.33%) versus +11.85%/yr (Sharpe +0.453, max drawdown -90.81%) for 1/N buy-and-hold. It passed both the deflated Sharpe ratio gate and StepM (`candidate`), outperformed 1/N in CAGR and Sharpe while cutting drawdown by 31.5 percentage points, and led out of sample after 2013 (+1.135 vs. +0.945 Sharpe).
