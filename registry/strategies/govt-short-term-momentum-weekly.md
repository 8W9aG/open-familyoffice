# GOVT short-term weekly momentum

## In brief

- **Claim:** Chasing 21-day `GOVT` momentum weekly should fail because lag-1 autocorrelation is negative (-0.044) and 5-bps spreads punish turnover (`docs/tickers/GOVT.md`).
- **Rule:** Weekly gate holding `GOVT` at 6% target volatility when trailing 21-day return exceeds zero, else bills.
- **Result:** 1.0% a year, Sharpe -0.25, max drawdown -5.4% over 2012-04-03 to 2026-12-28; rejected.

## Thesis

`GOVT` exhibits statistically significant lag-1 mean reversion (-0.044 versus a 0.016 standard error) and a 5-bps bid-ask spread (`docs/tickers/GOVT.md`). This falsification test checks whether short-horizon weekly trend chasing degrades net risk-adjusted returns below buy-and-hold.

## Rule

At each weekly rebalance, hold `GOVT` scaled to 6% target volatility (21-day realized volatility) whenever its trailing 21-day return exceeds zero. Hold three-month Treasury bills otherwise.

## Results

Over 2012-04-03 to 2026-12-28, net annual return is 0.99% at 3.02% volatility, yielding a Sharpe of -0.247 that underperforms `GOVT` buy-and-hold (-0.168). Daily turnover climbs to 4.51% (seven times the monthly trend rule), dragging cumulative costs to 9.4% and failing DSR (0.171), StepM, trading speed, and pool checks (`null_p = 0.758`). The strategy is **rejected** as expected.

## Caveats

Even with zero spreads, negative short-horizon autocorrelation in core Treasuries works against weekly trend chasing. `GOVT` is not an HMRC reporting fund.
