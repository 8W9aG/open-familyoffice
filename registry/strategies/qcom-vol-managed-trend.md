# QCOM volatility-managed trend

## In brief

- **Claim:** Volatility-managed trend following on `QCOM` should cut its 48.5% volatility and 86.8% drawdown while preserving upside (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `QCOM` when its 200-day return exceeds zero, scaled to 25% annualized volatility over a 21-day window, else hold bills.
- **Result:** 6.5% a year, Sharpe 0.28, max drawdown -57.5% over 1992-10-06 to 2026-12-28; rejected.

## Thesis

`QCOM` carries 48.53% annualized volatility and strong volatility clustering (0.272 lag-1 absolute autocorrelation). Scaling exposure inversely with realized volatility inside a 200-day uptrend tests [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md) on a single high-beta semiconductor stock.

## Rule

At each weekly rebalance, hold `QCOM` scaled to a 25% annualized volatility target (21-day window) whenever trailing 200-day return is positive, and hold three-month Treasury bills otherwise.

## Results

Over 1992-10-06 to 2026-12-28 (8,616 days), net annual return is 6.48% at 21.40% volatility (Sharpe 0.280, Sortino 0.420), far behind buy-and-hold (19.64% a year, Sharpe 0.573). Volatility targeting cut maximum drawdown from -86.75% to -57.54%, but scaling down during `QCOM`'s explosive high-volatility rallies erased most compounding. The strategy fails DSR (0.949), StepM, and the exposure null (`null_p = 0.956`), earning a `rejected` verdict.

## Caveats

`QCOM`'s positive skew (+0.87) and fat right tail (upper Hill alpha 2.39) penalize volatility scaling because the largest gains occur during high-volatility surges.
