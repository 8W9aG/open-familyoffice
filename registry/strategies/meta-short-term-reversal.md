# META weekly short-term reversal

## In brief

- **Claim:** Buying `META` after sharp five-day sell-offs exploits mildly negative lag-1 autocorrelation to generate an uncorrelated contrarian sleeve.
- **Rule:** Weekly, hold `META` scaled to an 18% volatility target (63-day realized volatility) only when its trailing five-day return is below -4%, and three-month bills otherwise.
- **Result:** Sharpe +0.43 and +4.6% a year, against buy-and-hold's +28.4% a year (Sharpe +0.82), from 2012 to 2026, with a drawdown of 16%; rejected.

## Thesis

`META` displays mildly negative lag-1 daily autocorrelation (-0.025, SE 0.017) alongside extreme kurtosis (21.69; `docs/tickers/META.md`). Testing a weekly -4% dip-buy rule falsifies whether short-term reversal survives `META`'s post-earnings drift (`data_through: 2026-12-29`).

## Test and result

Backtested over 3,609 daily periods from 2012-08-21 to 2026-12-29 (`backtests/meta-short-term-reversal.json`). Net return reached +4.63% a year at 8.29% volatility (Sharpe +0.432, Sortino +0.653, max drawdown -16.40%, market beta +0.20) while spending only 7.0% mean gross exposure in `META`. Its Deflated Sharpe Ratio of 0.9493 missed the 0.95 threshold by 0.0007 and StepM did not pass, yielding a **rejected** verdict.
