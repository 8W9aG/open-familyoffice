## In brief

- **Claim:** Positive quarterly earnings surprises drive post-earnings drift in `KO` (Bernard and Thomas, 1989).
- **Rule:** Daily, hold `KO` at 20% target vol when latest `earnings(sue)` is positive; else bills.
- **Result:** +9.57%/yr, Sharpe +0.522, DD −26.8%, DSR 0.926 over 1,926 days; rejected.

## Thesis

Coca-Cola's asset-light concentrate pricing power and international FX surprises generate steady quarterly earnings beats. Under Bernard and Thomas (1989), holding `KO` after positive standardized unexpected earnings (`earnings(sue) > 0`) tests whether single-stock post-earnings announcement drift outperforms passive `KO`.

## Result

From `2019-04-29` to `2026-12-23` (1,926 trading days), `ko-earnings-surprise-drift` returned +9.57%/yr at 14.7% volatility (Sharpe +0.522, max drawdown −26.8%, DSR 0.926), nearly matching buy-and-hold `KO` (+11.88%/yr, Sharpe +0.545, max drawdown −37.1%). It stayed invested 73.6% of days and cut maximum drawdown by 10.3 percentage points, posting an out-of-sample Sharpe of +0.724, yet failed DSR (0.926 vs 0.95), StepM, and excess-return checks.

## Caveats

- The `alpha-vantage-earnings` history for `KO` spans only 7.6 years (1,926 bars), too short to clear the 0.95 Deflated Sharpe Ratio threshold even at a +0.522 net Sharpe.
- Post-earnings drift works far better cross-sectionally across the S&P 100 (`pead-sp100-sue`, candidate, Sharpe +0.672) than on one mega-cap staple.
