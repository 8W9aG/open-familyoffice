# QCOM VIX-stress steep-curve rebound

## In brief

- **Claim:** Holding `QCOM` during high-VIX, steep-curve stress regimes should capture its +0.244% daily Condition 3 mean (`docs/tickers/QCOM.md`).
- **Rule:** Daily, hold `QCOM` scaled to 30% target volatility (21-day window) when FRED `VIXCLS` exceeds 25 and `T10Y2Y` exceeds zero, else hold bills.
- **Result:** 4.6% a year, Sharpe 0.24, max drawdown -28.5% over 1992-01-17 to 2026-12-28; rejected.

## Thesis

`QCOM`'s profile shows its highest daily mean return (+0.244% +/- 0.123% per day) in Condition 3 (high VIX, steep yield curve). Testing a daily vol-targeted rule on `VIXCLS > 25` and `T10Y2Y > 0` checks whether that descriptive quadrant translates into a standalone strategy.

## Rule

Each trading day, hold `QCOM` scaled to a 30% annualized volatility target (21-day window) whenever FRED `VIXCLS` exceeds 25 and FRED `T10Y2Y` exceeds zero, else hold three-month Treasury bills.

## Results

Over 1992-01-17 to 2026-12-28 (8,798 days), net annual return is 4.64% at 12.84% volatility (Sharpe 0.243, Sortino 0.363) with a tight -28.48% maximum drawdown versus -86.75% buy-and-hold. Post-2015 out-of-sample Sharpe reaches 0.642 versus 0.577 for buy-and-hold, showing genuine stress-rebound behavior. However, spending only 15.7% of days in the market limits full-sample DSR (0.925), fails StepM and the exposure null (`null_p = 0.469`), and yields a `rejected` verdict.

## Caveats

Because high-VIX steep-curve regimes occur infrequently (15.7% of days), idle cash dominates full-sample returns and daily threshold crossings generate 2.62% daily turnover.
