# Equity premium timing on the term spread, forecast-sized with buffer

Revision of `equity-premium-timing` for #1429, testing Carver forecast-scaled sizing, scale-up volatility targeting and a 10% trading buffer on a single-ticker SPY strategy.

## In brief

- **Claim:** Sizing SPY by the strength of the term-spread excess-return forecast and a 12% volatility target (up to 1.5x gross) with a 10% buffer improves risk-adjusted returns over on/off timing.
- **Rule:** Each quarter when the 40-quarter OLS excess-return forecast is positive, hold SPY at its Carver-scaled forecast times a 12% 63-bar volatility unit, up to 1.5x gross, with a 10% buffer.
- **Result:** Sharpe +0.45 against the baseline's +0.55 and SPY's +0.56 from 2003 to 2026, with a drawdown of 50% against 40%; candidate.

## Expectation before the test

Continuous sizing should let this one-ticker rule hold more SPY when the term-spread forecast is strong and less when it is weak or volatility is elevated. The risk is that a noisy macro regression scales up ahead of recessions and pays IBKR's 1.50% margin spread above 1x.

## Result

Tested with `scripts/backtest.py --family equity-premium-timing-sized` over 2003-04-02 to 2026-12-07 (5,959 periods), with IBKR costs, DTB3 cash and UK tax.

| Metric | Baseline (`equity-premium-timing`) | Sized (`equity-premium-timing-sized`) |
| --- | --- | --- |
| Verdict | candidate | candidate |
| A year | +9.4% | +8.1% |
| Sharpe ratio (over bills) | +0.55 | +0.45 |
| Sortino ratio | +0.77 | +0.62 |
| Return on capital | +9.62% | +8.39% |
| Max drawdown | −39.5% | −49.8% |
| Worst month | −12.6% | −20.0% |
| Turnover (per period) | 0.0009 | 0.0045 |
| Costs paid (% of start) | 0.1% | 0.5% |
| Mean gross exposure | 0.87 | 0.87 |
| DSR (family) | 0.992 | 0.974 |

Continuous sizing hurt this single-ticker macro rule across every metric. Scaling up on steep term-spread forecasts raised exposure entering recessions, deepening drawdown from −39.5% to −49.8% and cutting Sharpe from +0.55 to +0.45.
