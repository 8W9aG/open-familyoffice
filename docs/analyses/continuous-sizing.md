# Continuous sizing against on/off sizing (#1429)

Six strategies, each run beside a revision that sizes its position continuously. Run on 2026-12-08 by `scripts/backtest.py --family`, net of costs and before UK tax, at each strategy's own venue. Each pair has the same tickers, costs, tax regime and bill rate. The numbers come from `backtests/<strategy>.json`. The Sharpe and Sortino ratios are over the bill rate. *Worst month* is the worst calendar month of net returns. *Turnover* and *costs* are the records' own measures. Each revision is a trial in its family, so the DSR of every member of the family counts it (#7, #1217).

The sizing fields are those of `rule.sizing` (`registry/README.md`):

- `leverage` lets a volatility target scale the book up, to this gross at most.
- `weights: forecast` sizes by the score over its trailing mean absolute value, clipped to `forecast_cap`. This is Carver's forecast scaling.
- `buffer` keeps a position while its target stays within that fraction of it.

| Pair | Sizing of the revision | | Sharpe | Sortino | A year | Worst drawdown | Worst month | Turnover | Costs | Mean gross | Capital efficiency | DSR | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `time-series-momentum-long-nofut` (1994–2026) | on/off | on/off | +0.45 | +0.63 | +5.9% | -15.3% | -6.1% | 0.00978 | 0.318 | 0.70 | 0.0505 | 0.704 | rejected |
| `time-series-momentum-long-nofut-sized` (1994–2026) | weights: forecast, window: 63, target_volatility: 0.1, leverage: 1.5, forecast_cap: 2.0, buffer: 0.1, cap: 0.25 | sized | +0.54 | +0.73 | +4.8% | -7.1% | -3.4% | 0.0086 | 0.176 | 0.41 | 0.0547 | 0.839 | rejected |
| `equity-premium-timing` (2003–2026) | on/off | on/off | +0.55 | +0.77 | +9.4% | -39.5% | -12.6% | 0.000888 | 0.00143 | 0.87 | 0.0962 | 0.992 | candidate |
| `equity-premium-timing-sized` (2003–2026) | weights: forecast, window: 63, target_volatility: 0.12, leverage: 1.5, forecast_cap: 2.0, buffer: 0.1 | sized | +0.45 | +0.62 | +8.1% | -49.8% | -20.0% | 0.00449 | 0.00509 | 0.87 | 0.0839 | 0.974 | candidate |
| `futures-risk-parity-commodities` (2001–2026) | on/off | on/off | +0.55 | +0.77 | +5.4% | -20.6% | -10.3% | 0.00338 | 0.869 | 1.00 | 0.0372 | 0.977 | candidate |
| `futures-risk-parity-commodities-vol-target` (2001–2026) | weights: inverse_volatility, window: 252, target_volatility: 0.1, leverage: 2.0, buffer: 0.1 | sized | +0.55 | +0.77 | +7.2% | -30.0% | -13.8% | 0.00325 | 1.56 | 1.58 | 0.0358 | 0.978 | candidate |
| `commodity-momentum-tsmom` (2001–2026) | on/off | on/off | +0.35 | +0.48 | +5.0% | -50.8% | -9.9% | 0.00501 | 1.09 | 0.61 | 0.0587 | 0.308 | rejected |
| `commodity-momentum-tsmom-sized` (2001–2026) | weights: forecast, window: 252, cap: 0.5, target_volatility: 0.1, leverage: 2.0, forecast_cap: 2.0, buffer: 0.1 | sized | +0.36 | +0.50 | +4.0% | -25.1% | -7.6% | 0.00341 | 0.498 | 0.32 | 0.0749 | 0.333 | rejected |
| `crypto-trend-ma` (2015–2026) | on/off | on/off | -0.30 | -0.44 | -27.7% | -99.9% | -37.4% | 0.171 | 36.3 | 0.62 | -0.286 | 0.052 | rejected |
| `crypto-trend-ma-sized` (2015–2026) | weights: forecast, window: 20, target_volatility: 0.25, forecast_cap: 2.0, buffer: 0.1 | sized | +0.20 | +0.32 | +4.1% | -83.7% | -16.0% | 0.0813 | 18.3 | 0.27 | 0.201 | 0.520 | rejected |
| `pre-fomc-drift` (1994–2026) | on/off | on/off | +0.32 | +0.54 | +3.6% | -6.4% | -3.0% | 0.0632 | 0.348 | 0.03 | 0.334 | 0.667 | rejected |
| `pre-fomc-drift-sized` (1994–2026) | weights: forecast, window: 60, target_volatility: 0.15, leverage: 2.0, forecast_cap: 2.0 | sized | +0.28 | +0.47 | +3.4% | -4.1% | -3.4% | 0.0694 | 0.332 | 0.03 | 0.264 | 0.584 | rejected |

## What it shows

- **No sizing rule becomes a default.** The issue's test is help across most of the pairs, not one. The sized revision has the higher Sharpe ratio in 4 of 6 pairs, but two of those gains are 0.01 or less. Futures risk parity is the same at 0.55. Equity-premium timing (0.55 to 0.45) and pre-FOMC drift (0.32 to 0.28) are worse.
- **Forecast sizing cuts drawdowns where the signal is a trend.** In time-series momentum without futures, the Sharpe ratio rises from 0.45 to 0.54. The worst drawdown halves, from 15.3% to 7.1%, and the costs fall by 45%. Commodity TSMOM's worst drawdown falls from 50.8% to 25.1% at about the same Sharpe ratio. Both hold less on average: their mean gross falls from 0.70 to 0.41, and from 0.61 to 0.32.
- **Crypto trend gains the most, from a strategy that loses.** The on/off rule loses 27.7% a year. Its costs were 36.3 of capital, from switching the whole book. The sized revision has a Sharpe ratio of 0.20, after half the turnover and half the costs. It is still rejected.
- **Scaling up raises the return, not the Sharpe ratio.** Futures risk parity on commodities with `leverage: 2` holds a mean gross of 1.58. Its return a year rises from 5.4% to 7.2%, but its Sharpe ratio stays at 0.55. Its worst drawdown deepens from 20.6% to 30.0%, and its costs rise from 0.87 to 1.56.
- **A one-ticker event rule gains nothing from forecast scaling.** `pre-fomc-drift` holds only on statement eves, so its score has little range to scale. #1405's conditioning signal could give it some.
- **The trial count moves two verdicts.** Two members of the `pre-fomc-drift` family fall from candidate to rejected, because their DSR falls below 0.95 with the new trial. `fomc-cycle-even-weeks` goes from 0.960 to 0.949, and `pre-fomc-drift-overlay` from 0.953 to 0.940.
