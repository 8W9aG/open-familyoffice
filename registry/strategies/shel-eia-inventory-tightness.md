## In brief

- **Claim:** Owning `SHEL` only when US commercial crude stocks fall captures Theory of Storage convenience yield (Gorton, Hayashi, and Rouwenhorst, 2013).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 13-release `wpsr.crude` stocks fell and 126-day `SHEL` return is positive; else bills.
- **Result:** +0.92%/yr, Sharpe −0.057, DD −40.70%, DSR 0.381 over 7,089 days; rejected.

## Thesis

Falling US commercial crude oil inventories signal tight physical supply and rising convenience yields for upstream producers. Combining a 13-week EIA inventory drawdown with a positive 126-day `SHEL` trend tests whether physical tightness selects profitable energy regimes.

## Result

From `2011-11-08` to `2026-12-23` (3,803 trading days), `shel-eia-inventory-tightness` returned +0.70%/yr at 10.18% volatility (Sharpe −0.049, max drawdown −28.01%, DSR 0.425), earning a `rejected` verdict. Although it posted the smallest maximum drawdown among all ten `SHEL` strategies (−28.01% vs. −67.76% buy-and-hold), being invested only 32.2% of days trailed buy-and-hold (+6.54%/yr, Sharpe +0.306).

## Caveats

- Shell's integrated LNG, trading, and refining segments earn strong profits even when US crude stocks build, decoupling `SHEL` from domestic US inventory cycles.
- Exposure-null testing (`p = 0.852`) confirms no statistically significant timing skill.

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2011-11-08 to 2026-12-23 | 1998-10-20 to 2026-12-24 |
| Return a year, net | +0.70% | +0.92% |
| Sharpe ratio, net | -0.049 | -0.057 |
| Maximum drawdown | -28.0% | -40.7% |
| Benchmark's return a year | +6.54% | +6.45% |
| Benchmark's Sharpe ratio | +0.306 | +0.297 |
| Time in market | 32.2% | 31.4% |
| Deflated Sharpe ratio | 0.425 | 0.381 |

The verdict does not change.
