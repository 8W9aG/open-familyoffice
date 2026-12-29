# AAAU short-term pullback reversal

## In brief

- **Claim:** Buying `AAAU` after sharp 5-day pullbacks captures liquidity rebounds while staying in Treasury bills most weeks.
- **Rule:** Weekly, hold `AAAU` when its trailing 5-day return is below -2%, else three-month Treasury bills.
- **Result:** Net +2.27%/yr, Sharpe -0.03, max drawdown -17.9%; rejected.

## Thesis

Grounded in Ivanov (2013) and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). `AAAU` shows near-zero lag-1 autocorrelation (`-0.012`) alongside a 3 basis point quoted spread versus 1 basis point on `GLD`. This high-turnover rule tests whether short-horizon pullback buying overcomes `AAAU`'s wider spread drag.

## Result

Over 2018-08-28 to 2026-12-29 (2,095 bars), net return was +2.27%/yr at 8.44% volatility (Sharpe -0.025, Sortino -0.037, max drawdown -17.90%, 14.1% time in market) versus +13.52%/yr (Sharpe +0.653, max drawdown -34.73%) for `AAAU` buy-and-hold. It failed DSR (0.471) and StepM (`rejected`), earning less than Treasury bills as transaction costs and missed trends overwhelmed sporadic bounce gains.
