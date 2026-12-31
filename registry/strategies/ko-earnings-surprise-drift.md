## In brief

- **Claim:** Positive quarterly earnings surprises drive post-earnings drift in `KO` (Bernard and Thomas, 1989).
- **Rule:** Daily, hold `KO` at 20% target vol when latest `earnings(sue)` is positive; else bills.
- **Result:** +6.85%/yr, Sharpe +0.454, DD −26.8%, DSR 0.958 over 3,622 days; candidate.

## Thesis

Coca-Cola's asset-light concentrate pricing power and international FX surprises generate steady quarterly earnings beats. Under Bernard and Thomas (1989), holding `KO` after positive standardized unexpected earnings (`earnings(sue) > 0`) tests whether single-stock post-earnings announcement drift outperforms passive `KO`.

## Result

The numbers in this section are from the first run. The note of 2026-12-31 below has the current ones.

From `2019-04-29` to `2026-12-23` (1,926 trading days), `ko-earnings-surprise-drift` returned +9.57%/yr at 14.7% volatility (Sharpe +0.522, max drawdown −26.8%, DSR 0.926), nearly matching buy-and-hold `KO` (+11.88%/yr, Sharpe +0.545, max drawdown −37.1%). It stayed invested 73.6% of days and cut maximum drawdown by 10.3 percentage points, posting an out-of-sample Sharpe of +0.724, yet failed DSR (0.926 vs 0.95), StepM, and excess-return checks.

## Caveats

- The `alpha-vantage-earnings` history for `KO` spans only 7.6 years (1,926 bars), too short to clear the 0.95 Deflated Sharpe Ratio threshold even at a +0.522 net Sharpe.
- Post-earnings drift works far better cross-sectionally across the S&P 100 (`pead-sp100-sue`, candidate, Sharpe +0.672) than on one mega-cap staple.

## Note, 2026-12-31: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings, so the test started in April 2019. Now it holds each release since 2004, and the test starts on 2012-07-30. The run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone make the change.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Periods | 1,926 | 3,622 |
| Return a year, net | +9.57% | +6.85% |
| Sharpe ratio, net | +0.522 | +0.454 |
| Sharpe ratio of `KO` held | +0.545 | +0.488 |
| Maximum drawdown | −26.8% | −26.8% |
| Deflated Sharpe ratio | 0.926 | 0.958 |

The Sharpe ratio falls, but the longer test makes it more certain, so the DSR passes 0.95 by a small margin. That changes the verdict to `candidate`. The claim still fails: the rule's Sharpe ratio is below that of `KO` held, and StepM and the excess after costs and tax fail. The first caveat above, that the history is too short, no longer holds.
