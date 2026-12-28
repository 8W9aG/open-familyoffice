# GOVT volatility-managed long trend

## In brief

- **Claim:** Volatility-managed trend filtering should protect `GOVT` from multi-year rate-hike drawdowns while capturing bond bull markets (Moreira and Muir, 2017).
- **Rule:** Monthly trend gate holding `GOVT` scaled to 6% target volatility when trailing 200-day return exceeds zero, else bills.
- **Result:** 2.1% a year, Sharpe 0.07, max drawdown -7.5% over 2013-01-03 to 2026-12-28; rejected.

## Thesis

`GOVT` returned 1.14% a year at 4.77% volatility with an unrecovered 19.07% drawdown from August 2020 to October 2023 (`docs/tickers/GOVT.md`). Cutting exposure when the 200-day trend turns negative tests whether trend filtering converts core Treasuries into a positive-Sharpe standalone strategy.

## Rule

At each monthly rebalance, hold `GOVT` scaled to a 6% annualized volatility target (63-day realized volatility) whenever its trailing 200-day return exceeds zero. Hold three-month Treasury bills otherwise.

## Results

Over 2013-01-03 to 2026-12-28, net annual return is 2.06% at 3.17% volatility, raising Sharpe from -0.212 (buy-and-hold) to 0.075 and cutting maximum drawdown from -19.78% to -7.47%. Despite the drawdown relief and a post-2015 out-of-sample Sharpe of 0.726 (versus 0.177 buy-and-hold), the strategy is **rejected** because full-sample DSR (0.610), Romano-Wolf StepM, and pool qualification (`null_p = 0.185`) all fail.

## Caveats

`GOVT` launched in February 2012, so the test omits the 1982 to 2011 bond bull market. `GOVT` is not an HMRC reporting fund.
