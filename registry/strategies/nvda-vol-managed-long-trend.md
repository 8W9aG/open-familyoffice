# NVDA volatility-managed long trend

## In brief

- **Claim:** Volatility clustering (`0.220` lag-1 absolute autocorrelation) and `59.43%` annual volatility motivate cutting position size during turbulence (Moreira and Muir, 2017).
- **Rule:** Monthly 200-day trend on `NVDA`, volatility-scaled to 15% annualized, holding three-month Treasury bills when below trend.
- **Result:** 12.1% a year, Sharpe 0.75, max drawdown -33.4% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

`NVDA` compounded at 34.32% per year from 1999 to 2026 with 59.43% annual volatility and an 89.72% peak-to-trough crash in 2002 (`docs/tickers/NVDA.md`). Grounded in Moreira and Muir (2017) and [Expected Idiosyncratic Skewness](../../docs/literature/expected-idiosyncratic-skewness.md), scaling position size inversely to trailing 63-day volatility while gating on trailing 200-day return tests whether risk targeting tames single-stock crashes without sacrificing risk-adjusted return.

## Rule

At each monthly rebalance, hold `NVDA` when its trailing 200-day return is positive, scaled by trailing 63-day realized volatility to a 15% annualized target. Hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 12.13% at 14.67% volatility, giving a Sharpe ratio of 0.751 (Sortino 1.178) and a -33.40% maximum drawdown versus 32.36% CAGR, 0.744 Sharpe, and -89.72% drawdown for buy-and-hold `NVDA`. Deflated Sharpe ratio is 1.000 and Romano-Wolf StepM passes at 10% FWER. FF5 plus momentum alpha is +8.52% +/- 2.47% ($R^2 = 23.8\%$, market beta 0.30). Out-of-sample Sharpe after 2015-12-31 is 1.442 versus 1.294 for buy-and-hold.

## Caveats

Because `NVDA` averages nearly 60% volatility, the 15% target keeps mean gross exposure at 27.0% (73.3% time in market). Exposure-null testing fails (`p = 0.614`), so the strategy does not qualify for the shared pool, and absolute wealth lags unlevered buy-and-hold due to survivorship-heavy compounding.
