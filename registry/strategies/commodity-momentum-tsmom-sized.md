# Volatility-managed commodity futures momentum, forecast-sized with scale-up and buffer

Revision of `commodity-momentum-tsmom` for #1429, testing Carver forecast-scaled sizing, scale-up volatility targeting (up to 2x gross on unfunded futures) and a 10% trading buffer.

## In brief

- **Claim:** Forecast-scaled sizing with scale-up volatility targeting and a 10% buffer improves Sharpe ratio, drawdown and turnover on quarterly commodity futures momentum.
- **Rule:** Each quarter, size each of seven commodity futures with positive 252-day return by its Carver-scaled forecast, a 10% 252-day volatility target (up to 2x gross, 50% slot cap), and a 10% buffer.
- **Result:** Return +4.7% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.47, with a drawdown of 16%; rejected.

## Expectation before the test

Weighting each commodity trend by its normalized return strength and volatility, with a 10% buffer, should cut exposure in weak or choppy trends, lower roll costs and halve extreme drawdowns.

## Result

Tested with `scripts/backtest.py --family commodity-momentum-tsmom-sized` over 2001-10-02 to 2026-12-07 (6,344 periods), with IBKR costs, DTB3 cash and UK tax.

| Metric | Baseline (`commodity-momentum-tsmom`) | Sized (`commodity-momentum-tsmom-sized`) |
| --- | --- | --- |
| Verdict | rejected | rejected |
| A year | +5.0% | +4.0% |
| Sharpe ratio (over bills) | +0.35 | +0.36 |
| Sortino ratio | +0.48 | +0.50 |
| Return on capital | +5.87% | +7.49% |
| Max drawdown | −50.8% | −25.1% |
| Worst month | −9.9% | −7.6% |
| Turnover (per period) | 0.0050 | 0.0034 |
| Costs paid (% of start) | 108.7% | 49.8% |
| Mean gross exposure | 0.61 | 0.32 |
| DSR (family) | 0.308 | 0.333 |

Forecast sizing and the buffer cut max drawdown in half (−50.8% to −25.1%), cut costs by more than half (108.7% to 49.8%), raised return on capital (+5.87% to +7.49%), and nudged Sharpe and Sortino higher. The strategy stays `rejected` under the 5-trial family DSR.
