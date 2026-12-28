# NVDA weekly short-term momentum

## In brief

- **Claim:** Tests whether fast weekly trend following overcomes `NVDA`'s slight negative lag-1 and lag-5 autocorrelation (`-0.010`, `-0.022`) and higher turnover (Jegadeesh and Titman, 1993).
- **Rule:** Weekly momentum on `NVDA`, volatility-scaled to 15%, holding `NVDA` when both 21-day and 63-day returns are positive.
- **Result:** 7.5% a year, Sharpe 0.52, max drawdown -41.8% over 1999-04-27 to 2026-12-24; candidate.

## Thesis

Short-horizon momentum can react quickly to earnings breakouts or governance shocks, but `NVDA`'s daily tape shows mild negative autocorrelation at lags 1 (-0.010) and 5 (-0.022) alongside 59.43% annual volatility (`docs/tickers/NVDA.md`). Testing a weekly 21-day and 63-day filter measures whether faster reaction beats monthly trend after spreads.

## Rule

At each weekly rebalance, hold `NVDA` scaled to a 15% annualized volatility target (63-day window) when both trailing 21-day and 63-day returns are positive. Hold three-month Treasury bills otherwise.

## Results

Over 1999-04-27 to 2026-12-24, net annual return is 7.51% at 11.38% volatility, giving a Sharpe ratio of 0.524 (Sortino 0.848) and a -41.76% maximum drawdown versus 0.779 Sharpe and -89.72% drawdown for buy-and-hold `NVDA`. Deflated Sharpe ratio is 0.997, while Romano-Wolf StepM does not pass. FF5 plus momentum alpha is +4.44% +/- 2.15% ($R^2 = 10.2\%$, market beta 0.16).

## Caveats

Weekly rebalancing is the weakest of the ten `nvda-*` rules. Turnover rises more than fivefold over monthly trend (0.0154 vs 0.0028), cost drag increases fivefold, and fast whipsaw cuts CAGR from 12.13% to 7.51%.
