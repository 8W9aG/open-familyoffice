# Simple Dynamic Stock/Bond/Gold Portfolios

## Citation

Nikhil Devanathan, Alexandros E. Tzikas and Stephen P. Boyd. Stanford manuscript, 7 September 2026. [Code](https://github.com/cvxgrp/simple-portfolio-code). [Simple Dynamic Stock/Bond/Gold Portfolios](https://www.web.stanford.edu/~boyd/papers/pdf/stock_bond_gold_portfolios.pdf#page=1).

## Status

**planned**. #5061 isolates volatility targeting and the role of gold.

## Read

An AI assistant read the Stanford PDF simulation assumptions, portfolio equations, performance tables and sensitivity discussion. It did not run the authors’ code on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Volatility scaling improves risk adjusted performance. Return forecasts improve it further in this sample.

**Method.** Monthly long-only portfolios use SPY, AGG, GLD and cash. Yahoo supplies adjusted closes. FRED supplies federal funds and core CPI. The authors estimate volatility over eleven trading days and target 7% annually.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 1 January 2006 to 1 January 2026 | Five basis point spread, 2.5 basis point half spread. Sharpe uses annualized compound growth relative to cash |
| 60/40, fixed then volatility controlled | Sharpe 0.56 then 0.71. Drawdown 33.7% then 16.9% |
| 50/30/20, fixed then volatility controlled | Sharpe 0.70 then 0.82. Drawdown 27.1% then 15.9% |
| Simple and full Markowitz | Sharpe 0.91 and 1.08. Full portfolio realized volatility 9.0% |
| Full Markowitz Sharpe in three consecutive five-year periods starting in 2006 | 1.34, 0.86 and 1.16 |
| Risk allocation benchmarks at common target | Sharpe 0.60 to 0.85 |

## Where the claims go beyond the evidence

**Attribution.** Early results precede the recent gold rally but do not reproduce a full sample without gold after 2022. The optimizer changes weights and turnover as well as forecasts.

## Use in this repo

**Connection.** The option portfolio in #4917 also has nonlinear losses. Scaling recent volatility can increase exposure before a jump. Preserve stress limits and compare with fixed risk weights.

**Test.** Rebuild common price histories from `registry/datasets/yahoo-finance.yaml`. Hold risk estimates constant while disabling return forecasts. Test the separate 126-day momentum scaling rule in #4623 without attributing it to this paper.
