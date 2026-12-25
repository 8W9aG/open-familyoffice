# Crypto trend on a 20-day moving average, forecast-sized with buffer

Revision of `crypto-trend-ma` for #1429, testing Carver forecast-scaled sizing, a 25% volatility target (unlevered on spot Coinbase Exchange) and a 10% trading buffer.

## In brief

- **Claim:** Continuous forecast-scaled sizing with a 25% volatility target and a 10% trading buffer sharply reduces turnover and costs on daily 20-day moving-average crypto trend.
- **Rule:** Each day when close exceeds the 20-day mean, hold BTC-USD and ETH-USD sized by their Carver-scaled price-to-MA spread times a 25% 20-day volatility unit (capped at 1x) with a 10% buffer.
- **Result:** Sharpe +0.20 against the baseline's −0.30 and 1/N's +0.95 from 2015 to 2026, with a drawdown of 84% against 100%; rejected.

## Expectation before the test

`crypto-trend-ma` suffers severe whipsaw turnover and fee drag from daily 100%/0% switches on Coinbase Exchange. Scaling smoothly by distance above the moving average, targeting 25% volatility and adding a 10% buffer should cut turnover and costs substantially.

## Result

Tested with `scripts/backtest.py --family crypto-trend-ma-sized` over 2015-08-11 to 2026-12-07 (4,137 periods), with Coinbase Exchange fees, DTB3 cash and UK tax.

| Metric | Baseline (`crypto-trend-ma`) | Sized (`crypto-trend-ma-sized`) |
| --- | --- | --- |
| Verdict | rejected | rejected |
| A year | −27.7% | +4.1% |
| Sharpe ratio (over bills) | −0.30 | +0.20 |
| Sortino ratio | −0.44 | +0.32 |
| Return on capital | −28.60% | +20.10% |
| Max drawdown | −99.9% | −83.7% |
| Worst month | −37.4% | −16.0% |
| Turnover (per period) | 0.1706 | 0.0813 |
| Costs paid (% of start) | 3630.1% | 1827.6% |
| Mean gross exposure | 0.62 | 0.27 |
| DSR (family) | 0.052 | 0.520 |

Continuous sizing and the 10% buffer cut daily turnover in half, turned annual return from −27.7% to +4.1%, and raised Sharpe by +0.50 (from −0.30 to +0.20). Even so, it still trails passive 1/N (+0.95 Sharpe) and remains `rejected`.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.19 to +0.20, and the largest drawdown goes from 79.2% to 79.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
