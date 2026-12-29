# VGIT weekly intermediate Treasury momentum

## In brief

- **Claim:** Faster weekly rebalancing on intermediate Treasury momentum reacts more quickly to FOMC rate pivots (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Weekly rebalance into `VGIT` scaled to 5% target volatility whenever trailing 126-day return is positive, holding Treasury bills otherwise.
- **Result:** 2.1% a year, Sharpe 0.20, max drawdown -5.2% over 2010-06-02 to 2026-12-28; rejected.

## Thesis

Intermediate Treasury yields reprice rapidly around FOMC meetings and inflation prints (`docs/tickers/VGIT.md`). Increasing rebalance frequency from monthly to weekly with a 126-day lookback tests whether faster exits improve standalone `VGIT` risk-adjusted returns after trading costs.

## Rule

At each weekly rebalance, check whether `VGIT`'s trailing 126-day return is positive. Hold `VGIT` scaled by trailing 63-day volatility to a 5% annualized target when positive, and hold three-month Treasury bills otherwise.

## Results

Over 2010-06-02 to 2026-12-28, net annual return is 2.09% at 2.80% volatility, producing a 0.198 Sharpe ratio (Sortino 0.284) and cutting maximum drawdown from -16.56% to -5.23%. It improves over monthly 200-day trend (0.095 Sharpe) but doubles turnover to 1.41% per day. Deflated Sharpe is 0.790 (StepM false, rejected), with exposure-null p-value 0.148 and FF5 plus momentum alpha +1.16% +/- 0.63% ($R^2 = 11.6\%$).

## Caveats

Weekly rebalancing increases transaction drag and whipsaw around flat yield curves. Even with faster exits, standalone intermediate Treasury momentum cannot clear the 0.95 deflated Sharpe bar.
