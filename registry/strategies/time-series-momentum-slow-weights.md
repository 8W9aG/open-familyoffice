# Time-series momentum with ETFs and year-long volatility weights

Draw `draw-1202033539`: a revise draw for `time-series-momentum` (monthly, a strategy that holds crypto). It is a new trial in that family. `time-series-momentum` and `time-series-momentum-etf` stay published unchanged. This thesis was written before any test.

## What failed so far

- `time-series-momentum` (GC and CL futures): costs took 59% of its Sharpe ratio, and its net Sharpe ratio was 0.45.
- `time-series-momentum-etf` (GLD and USO in their place, draw-1202023642): costs fell to 35% of the Sharpe ratio, still over the trading-speed check's limit of a third, and the net Sharpe ratio rose to 0.47. Both trail 1/N, which BTC-USD's rise dominates.

## The claim

Much of the turnover left is the volatility weights, not the trend signs. Each month the weights are inverse to each asset's volatility over the last 63 bars, and BTC-USD's volatility swings most, so its share of the book moves most from month to month. Measuring volatility over 252 bars makes the weights steadier, which cuts costs to under a third of the Sharpe ratio without weakening the signal.

## The mechanism

Volatility clusters over weeks and months, but its level over a year moves slowly. A 252-bar window still sizes each asset to about the same risk, but it ignores most of the short bursts that a 63-bar window chases. The trend sign, from the same 252-bar return, is unchanged. So the book trades mostly when a trend flips, not when a quarter's volatility does.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`. They size by an ex-ante volatility estimate, an exponentially weighted one with a centre of mass of 60 days.
- Carver, *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`: costs should be counted in Sharpe ratio units, with a ceiling of 0.13 a year. The harness's `trading speed` check fails when costs take more than a third of the Sharpe ratio before costs.

## The exact rule

`time-series-momentum-etf`'s rule with one value changed: `vol_window: 252` in place of 63. Tickers SPY, TLT, GLD, USO, EURUSD and BTC-USD; monthly; each asset long if its 252-weekday-bar return is above zero and short if below; weights inverse to volatility over `vol_window` bars; gross 1. The benchmark is 1/N of the six. The rule's shape is unchanged, so it is a trial in the same family.

## The result expected, and what refutes it

Expected: costs at or under a third of the Sharpe ratio, and a net Sharpe ratio at or above `time-series-momentum-etf`'s 0.47.

Refuted if costs still take more than a third of the Sharpe ratio, or the net Sharpe ratio falls below 0.47.
