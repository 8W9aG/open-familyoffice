## In brief

- **Claim:** Monthly dual-momentum rotation between high-dividend equities (`SPYD`) and gold (`GLD`) harvests their near-zero +0.060 correlation (Asness, Moskowitz, and Pedersen, 2013).
- **Rule:** Monthly, hold the stronger of `SPYD` or `GLD` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +9.06%/yr, Sharpe +0.604, DD −33.73%, DSR 0.997 over 5,340 days; candidate.

## Thesis

`SPYD` delivers ~4.5% dividend income with cyclical equity risk while `GLD` pays no yield and rallies during real-rate and monetary-stress regimes (+0.060 daily correlation). Selecting the stronger 126-day trend under a 200-day filter tests whether genuine cross-asset independence rescues momentum rotation on `SPYD`.

## Result

From `2005-10-04` to `2026-12-24` (5,340 trading days), `spyd-gld-income-gold-barbell` returned +9.06%/yr at 13.15% volatility (Sharpe +0.604, Sortino +0.855, max drawdown −33.73%, DSR 0.997), earning a `candidate` verdict and passing StepM. Across 12 trades (79.3% invested, market beta 0.09), it beat 1/N `{SPYD, GLD}` on Sharpe (+0.604 vs. +0.523) and max drawdown (−33.73% vs. −43.95%), outperforming both pre-2011 (+1.127 vs. +0.981) and post-2011 out of sample (+0.554 vs. +0.438).

## Caveats

- Even as the suite's sole StepM winner, the monthly Sharpe gap over 1/N did not pass the excess-after-costs-and-tax significance gate, and annual return (+9.06%) trailed 1/N slightly (+9.46%).
- Neither `SPYD` nor `GLD` holds UK HMRC reporting-fund status, creating offshore income tax friction on switches for UK taxable investors.
