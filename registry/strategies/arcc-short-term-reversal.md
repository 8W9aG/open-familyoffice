# ARCC weekly trend-filtered short-term reversal

## In brief

- **Claim:** Buying `ARCC` after weekly pullbacks inside an uptrend harvests its negative short-horizon autocorrelation (`-0.045` lag 1).
- **Rule:** Weekly, hold `ARCC` when trailing 5-day return is negative and 200-day return is positive, scaled to 15% volatility, else T-bills.
- **Result:** Net +0.50%/yr, Sharpe -0.16, max drawdown -27.9%; rejected.

## Thesis

Grounded in Jegadeesh (1990) and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). `ARCC`'s negative lag-1 (`-0.045`) and lag-5 (`-0.028`) return autocorrelations suggest short-term mean reversion after liquidity-driven dips, motivating a weekly dip-buying rule gated by the 200-day trend.

## Result

Over 2005-07-26 to 2026-12-28 (5,390 bars), net return was +0.50%/yr at 7.08% volatility (Sharpe -0.158, Sortino -0.212, max drawdown -27.85%) versus +9.31%/yr (Sharpe +0.400, max drawdown -80.18%) for `ARCC` buy-and-hold. Weekly transaction costs and missing sustained dividend-carry rallies produced a negative net Sharpe, failing both DSR and StepM (`rejected`).
