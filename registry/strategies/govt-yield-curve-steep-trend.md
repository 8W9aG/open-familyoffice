# GOVT steep yield-curve trend

## In brief

- **Claim:** Holding `GOVT` only when the 10Y-2Y yield curve is steep should capture term premia and dodge inverted-curve rate shocks (Ludvigson and Ng, 2009).
- **Rule:** Monthly gate holding `GOVT` at 6% target volatility when `T10Y2Y` exceeds zero and trailing 200-day return is positive, else bills.
- **Result:** 2.0% a year, Sharpe 0.04, max drawdown -7.5% over 2013-01-03 to 2026-12-28; rejected.

## Thesis

[The Information in Long-Maturity Forward Rates](../../docs/literature/fama-bliss-forward-rates.md) and [Macro Factors in Bond Risk Premia](../../docs/literature/macro-factors-bond-risk-premia.md) link positive term spreads to higher expected Treasury excess returns. Combining `T10Y2Y > 0` with a 200-day trend filter tests whether curve steepness improves standalone `GOVT` trend following.

## Rule

At each monthly rebalance, hold `GOVT` scaled to 6% target volatility whenever FRED `T10Y2Y` exceeds zero and `GOVT`'s trailing 200-day return exceeds zero. Hold three-month Treasury bills otherwise.

## Results

Over 2013-01-03 to 2026-12-28, net annual return is 1.96% at 3.01% volatility (Sharpe 0.044 versus -0.212 buy-and-hold), matching the -7.47% drawdown of the ungated trend rule. Adding the `T10Y2Y` filter trims time in market from 49.4% to 45.8% and lowers Sharpe from 0.075 to 0.044. DSR (0.566), StepM, and pool checks (`null_p = 0.213`) fail, so the strategy is **rejected**.

## Caveats

The 2022 bond crash began while `T10Y2Y` was still positive, limiting the slope gate's early-warning value. `GOVT` is not an HMRC reporting fund.
