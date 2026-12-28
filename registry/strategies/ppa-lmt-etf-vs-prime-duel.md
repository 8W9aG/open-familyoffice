# PPA versus LMT diversified-ETF-versus-prime duel

## In brief

- **Claim:** Rotating between diversified `PPA` and top pure-play prime `LMT` tests whether sector breadth beats single-prime concentration across procurement cycles (Antonacci, 2014; Rogerson, 1994).
- **Rule:** Monthly dual-momentum switch between `PPA` and `LMT` using 126-day score, 200-day trend gate, and 15% target volatility.
- **Result:** 9.2% a year, Sharpe 0.38, max drawdown -29.5% over 1962-11-02 to 2026-12-28; candidate.

## Thesis

`PPA` holds 67 to 70 aerospace and defense names capped at 10% each, whereas `LMT` concentrates 72% of sales in U.S. government defense contracts (`docs/tickers/LMT.md`, `docs/tickers/PPA.md`). Monthly rotation tests whether shifting between commercial-plus-defense breadth (`PPA`) and pure-play prime momentum (`LMT`) improves risk-adjusted returns.

## Rule

At each monthly rebalance, rank `PPA` and `LMT` by trailing 126-day return. Hold the stronger asset scaled to 15% annualized volatility when its trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 1962-11-02 to 2026-12-28 (16,142 bars), net annual return is 9.20% at 13.30% volatility, achieving a Sharpe ratio of 0.384 versus 0.306 for 1/N buy-and-hold. Maximum drawdown plunges from -95.31% (legacy Lockheed distress) to -29.49%. The strategy clears DSR (0.999) and **passes Romano-Wolf StepM**, though it misses the shared pool (`null_p = 0.486`). FF5 plus momentum alpha is +0.18% +/- 1.48% (`19.2%` $R^2$), and post-2013 out-of-sample Sharpe is 0.710 versus 0.803 for 1/N.

## Caveats

Because `PPA` launched in October 2005, the first 43 years of the backtest evaluate trend-filtered `LMT` alone, so the StepM pass largely reflects long-horizon `LMT` crash avoidance rather than pure post-2005 ETF-versus-prime switching.
