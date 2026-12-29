# QCOM steep yield-curve trend

## In brief

- **Claim:** Gating `QCOM` trend exposure on a positive 10Y-2Y Treasury spread should capture its steep-curve gains while avoiding inverted-curve drag (`docs/tickers/QCOM.md`).
- **Rule:** Weekly, hold `QCOM` scaled to 25% target volatility when FRED `T10Y2Y` and trailing 126-day return both exceed zero, else hold bills.
- **Result:** 1.8% a year, Sharpe 0.05, max drawdown -67.8% over 1992-06-23 to 2026-12-28; rejected.

## Thesis

In `docs/tickers/QCOM.md`, steep yield-curve conditions (`T10Y2Y > 0`) average +0.123% to +0.244% daily returns versus +0.061% under flat or inverted curves. Combining a positive curve gate with 126-day trend and volatility scaling tests whether macro curve conditioning improves risk-adjusted returns.

## Rule

At each weekly rebalance, hold `QCOM` scaled to a 25% annualized volatility target (63-day window) whenever FRED `T10Y2Y` exceeds zero and trailing 126-day return is positive, else hold three-month Treasury bills.

## Results

Over 1992-06-23 to 2026-12-28 (8,689 days), net annual return collapses to 1.77% at 18.17% volatility (Sharpe 0.047, Sortino 0.068, max drawdown -67.75%) versus 19.41% a year and 0.568 Sharpe for buy-and-hold. Out of sample after 2015, Sharpe falls to -0.217 versus 0.577 for buy-and-hold because the 2022–2024 curve inversion kept the strategy out of `QCOM`'s recovery. It fails DSR (0.608), StepM, and the exposure null (`null_p = 0.997`), earning `rejected`.

## Caveats

Conditioning a single growth equity on `T10Y2Y > 0` misses sustained bull rallies that occur while the yield curve stays inverted.
