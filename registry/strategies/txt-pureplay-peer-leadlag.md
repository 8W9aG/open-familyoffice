# TXT pure-play peer pseudo-conglomerate lead-lag

## In brief

- **Claim:** Lagged 21-day positive returns in pure-play defense (`PPA`) and industrial (`CAT`) peers predict `TXT` returns via conglomerate information-processing lag.
- **Rule:** Monthly, hold `TXT` when both `PPA` and `CAT` posted positive trailing 21-day returns, scaled to 20% annualized volatility, else three-month Treasury bills.
- **Result:** Net -1.53%/yr, Sharpe -0.17, max drawdown -54.7%; rejected.

## Thesis

Grounded in Cohen and Lou (2012) ([complicated-firms.md](../../docs/literature/complicated-firms.md)) and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). Pure-play aerospace-defense and industrial leaders proxy a live two-segment pseudo-conglomerate signal for multi-segment `TXT`.

## Result

Over 2005-12-02 to 2026-12-28 (5,299 bars), net return was -1.53%/yr at 13.88% volatility (Sharpe -0.174, max drawdown -54.73%) versus +3.93%/yr (Sharpe +0.263, max drawdown -94.74%) for `TXT` buy-and-hold. In liquid post-2005 S&P 500 trading, waiting for 21-day confirmation from `PPA` and `CAT` arrives too late to capture a complexity lag and whipsaws through cyclical turns. It failed DSR and StepM.
