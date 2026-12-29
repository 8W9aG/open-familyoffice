# ARCC five-asset credit-spectrum stack

## In brief

- **Claim:** Rotating across private credit (`ARCC`), public credit (`HYG`, `LQD`), intermediate Treasuries (`IEF`), and gold (`GLD`) beats 1/N after costs.
- **Rule:** Monthly, hold the top two by 126-day return when 200-day return is positive, scaled to 12% volatility, else T-bills.
- **Result:** Net +6.49%/yr, Sharpe +0.52, max drawdown -19.9%; candidate.

## Thesis

Grounded in Antonacci (2014), Erel, Flanagan, and Weisbach (2024), and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Spanning private direct lending, high-yield bonds, investment-grade bonds, intermediate Treasuries, and gold tests whether dual momentum harvests `ARCC`'s yield in expansions and rotates into safe havens during credit stress.

## Result

Over 2003-06-03 to 2026-12-28 (5,931 bars), net return was +6.49%/yr at 9.89% volatility (Sharpe +0.515, Sortino +0.719, max drawdown -19.87%) versus +6.08%/yr (Sharpe +0.490, max drawdown -29.42%) for 1/N buy-and-hold. It was the only `arcc-*` strategy to beat 1/N on both return and net Sharpe, passing both the deflated Sharpe ratio gate and the after-the-source check (`candidate`), though not StepM.
