# Long-only time-series momentum without continuous futures, forecast-sized with buffer

Revision of `time-series-momentum-long-nofut` for #1429, testing Carver forecast-scaled sizing, scale-up volatility targeting and a 10% trading buffer on the same nine non-futures instruments.

## In brief

- **Claim:** Forecast-scaled sizing with a 10% volatility target (up to 1.5x gross) and a 10% trading buffer raises the Sharpe ratio and cuts drawdown over capped inverse-volatility weights.
- **Rule:** Each month, size every instrument with a positive 252-weekday return by its Carver-scaled forecast, a 10% 63-bar volatility target (capped at 25% per slot and 1.5x gross), and a 10% trading buffer.
- **Result:** Sharpe +0.58 and +5.2% a year, against bills' +2.6% a year, from 1994 to 2026, with a drawdown of 7%; rejected.

## Expectation before the test

Forecast scaling should allocate more capital to stronger trends while a 10% volatility target and 10% buffer cut both drawdown and monthly rebalancing turnover relative to `time-series-momentum-long-nofut`. Because the family now counts 19 trials, DSR remains the verdict hurdle.

## Result

Tested with `scripts/backtest.py --family time-series-momentum-long-nofut-sized` over 1994-02-02 to 2026-12-07 (8,544 periods), with IBKR costs, DTB3 cash and UK tax.

| Metric | Baseline (`time-series-momentum-long-nofut`) | Sized (`time-series-momentum-long-nofut-sized`) |
| --- | --- | --- |
| Verdict | rejected | rejected |
| A year | +5.9% | +4.8% |
| Sharpe ratio (over bills) | +0.45 | +0.54 |
| Sortino ratio | +0.63 | +0.73 |
| Return on capital | +5.05% | +5.47% |
| Max drawdown | −15.3% | −7.1% |
| Worst month | −6.1% | −3.4% |
| Turnover (per period) | 0.0098 | 0.0086 |
| Costs paid (% of start) | 31.8% | 17.6% |
| Mean gross exposure | 0.70 | 0.41 |
| DSR (family) | 0.704 | 0.839 |

Continuous sizing improved every risk-adjusted metric: Sharpe rose by +0.09, Sortino by +0.10, return on capital by +0.42 pp, max drawdown fell by more than half, and costs nearly halved. The strategy still finishes `rejected` because its family-deflated DSR (0.839) sits below 0.95.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.23% | +5.23% |
| Sharpe ratio, net | +0.585 | +0.585 |
| Maximum drawdown | -7.5% | -7.5% |
| Costs, of capital | 14.6% | 14.7% |
| Deflated Sharpe ratio | 0.620 | 0.616 |

The verdict does not change.
