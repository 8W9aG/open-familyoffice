# QCOM short-term reversal in uptrend

## In brief

- **Claim:** Buying five-day pullbacks inside a 200-day uptrend should harvest `QCOM`'s -0.024 lag-1 and lag-5 autocorrelation (Lehmann, 1990).
- **Rule:** Daily, hold `QCOM` unlevered when trailing 5-day return is below -3% and trailing 200-day return exceeds zero, else hold bills.
- **Result:** -5.3% a year, Sharpe -0.29, max drawdown -92.8% over 1992-10-01 to 2026-12-28; rejected.

## Thesis

`QCOM`'s profile shows mild negative daily autocorrelation at lags 1 and 5 (-0.024 against a 0.011 Bartlett standard error). Conditioning five-day pullbacks on a positive 200-day trend tests whether [Lehmann (1990)](../../docs/literature/weekly-reversal-lehmann.md) short-term reversal survives trading costs on a single volatile chip stock.

## Rule

Each trading day, hold `QCOM` at 100% weight whenever trailing 5-day return is below -3% and trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 1992-10-01 to 2026-12-28 (8,619 days), net annual return is -5.34% at 21.43% volatility (Sharpe -0.291, Sortino -0.428) with a catastrophic -92.78% maximum drawdown. The strategy is in the market only 12.5% of days yet churns 9.19% daily turnover, producing -8.61% +/- 3.21% FF5 plus momentum alpha, DSR 0.044, and `null_p = 0.998`. It is decisively `rejected`.

## Caveats

Sharp five-day drops in `QCOM` often coincide with earnings misses, customer-loss headlines, or litigation shocks that continue lower rather than bouncing.
