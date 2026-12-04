# Time-series momentum, long only, with a trend filter

A new trial in the `time-series-momentum` family, from issue #1870, not from a draw. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-only`

Its write-up and description say it holds only those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-day return is above zero. Its spec has `side: long` with no `top` and no `when`, and `weights: inverse_volatility` doesn't read the score. So its backtest held all six assets every month: time in market 1.0 and a mean gross exposure of 99.98% (`backtests/time-series-momentum-long-only.json`). It tested an inverse-volatility book, not a trend rule. Its recorded net Sharpe ratio is +0.42, with a drawdown of −47.8%, and its verdict is rejected.

## The claim

The trend rule that `time-series-momentum-long-only` describes, run as described, does better than the book that its backtest held: a higher net Sharpe ratio and a shallower drawdown.

## The mechanism

Huang, Li, Wang and Zhou (2020) find that time-series momentum's profit comes from its long legs. A long-only trend rule holds an asset after a year of gains and moves to bills after a year of losses. It so avoids part of a long fall, such as SPY's from 2000 to 2002, when SPY was the only one of the six that traded. The cost is the return given up when a trend turns up again before the 252-bar return turns positive.

## The sources

- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`. It gives no sample end here, and was published in 2020.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- `time-series-momentum-long-only`'s run, and `time-series-momentum-long-capped-fx` (#1869), which found the missing filter.

## The exact rule

`time-series-momentum-long-only`'s spec with one addition: `when: return(price, lookback) > $zero`, with `zero: 0`. Each month, the assets among SPY, TLT, GLD, USO, EURUSD and BTC-USD whose return over the last 252 weekday bars is above zero are held, weighted inverse to their volatility over the last 252 bars and scaled to a gross of 1. With none above zero, the book is in bills. `family: time-series-momentum`. Benchmark: 1/N of the six.

## The result expected, and what refutes it

Expected: a time in market below 1.0, a net Sharpe ratio above `time-series-momentum-long-only`'s +0.42, and a drawdown shallower than its −47.8%.

Refuted if the net Sharpe ratio is at or below +0.42, or the drawdown is −47.8% or deeper.
