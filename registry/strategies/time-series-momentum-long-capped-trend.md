# Time-series momentum, long only and capped at a third, with a trend filter

A new trial in the `time-series-momentum` family, from issue #1870, not from a draw. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-capped`

Its write-up and description say it holds only those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-day return is above zero, each capped at a third. Its spec has `side: long` with no `top` and no `when`, and `weights: inverse_volatility` doesn't read the score. So its backtest held all six assets every month, with time in market 1.0 (`backtests/time-series-momentum-long-capped.json`). Its mean gross exposure of 80.7% came from the cap alone, mostly before the other five listed. Its recorded net Sharpe ratio is +0.51, with a drawdown of −22.7%, and its verdict is rejected.

## The claim

The capped trend rule that `time-series-momentum-long-capped` describes, run as described, does better than the capped book that its backtest held: a higher net Sharpe ratio, and a drawdown no deeper.

## The mechanism

As for `time-series-momentum-long-trend`: a long-only trend rule moves an asset to bills after a year of losses, and so avoids part of a long fall. The cap at a third keeps the book from concentrating when only one or two assets trend up, so the rest stays in bills.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in 2009, and it was published in 2012.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts.
- `time-series-momentum-long-capped`'s run, and `time-series-momentum-long-capped-fx` (#1869), which found the missing filter.

## The exact rule

`time-series-momentum-long-capped`'s spec with one addition: `when: return(price, lookback) > $zero`, with `zero: 0`. Each month, the assets among the six whose return over the last 252 weekday bars is above zero are weighted inverse to their 252-bar volatility, scaled to a gross of 1, and each share is capped at a third (`third: 0.3333`), with the rest in bills. `family: time-series-momentum`. Benchmark: 1/N of the six.

## The result expected, and what refutes it

Expected: a time in market below 1.0, a net Sharpe ratio above `time-series-momentum-long-capped`'s +0.51, and a drawdown no deeper than its −22.7%.

Refuted if the net Sharpe ratio is at or below +0.51, or the drawdown is deeper than −22.7%.
