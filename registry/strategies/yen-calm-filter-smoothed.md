# Long the dollar against the yen while the VIX is calm, on a smoothed VIX

Draw `draw-1202113423`: a revise draw for `yen-calm-filter` (daily, fx). `yen-calm-filter` stays published unchanged. This thesis was written before any test.

## What failed in `yen-calm-filter`

It holds USDJPY long each day while the VIX is below its median of the last 252 daily values, and bills otherwise. It is rejected: +0.2% a year net, a Sharpe ratio of 0.07 against USDJPY's 0.54, and a DSR of 0.643. Its turnover was 7.4% a day, because the day's VIX crosses its median back and forth. Costs took 85% of a small positive Sharpe ratio before costs. Its FX fills also pay the stock venue's per-share fee (#1189), which inflates every trade.

## The claim

Most of those crossings are noise: a one-day VIX spike that reverses the next day. A 20-day average of the VIX crosses its yearly median far less often, but still marks the spells of stress in which the yen gains. So holding USDJPY while the smoothed VIX is below its median keeps the signal, cuts the trading, and lifts the net Sharpe ratio well above 0.07.

## The mechanism

As in `yen-calm-filter`: the yen is a safe haven, rising against the dollar when risk and volatility rise (Ranaldo and Söderlind 2010), as carry trades funded in yen unwind and Japanese investors bring money home. Those spells last weeks, not days, so a signal that moves on a weekly scale fits them better than the day's VIX.

## The sources

- Ranaldo and Söderlind (2010), *Review of Finance* 14(3). #1082 holds its review.
- `yen-calm-filter`'s run.

## The exact rule

`yen-calm-filter`'s rule with the VIX smoothed: hold USDJPY while `mean(series(fred.VIXCLS), smooth) < median(series(fred.VIXCLS), window)`, with `smooth: 20` and `window: 252` daily VIX values, and bills otherwise. USDJPY earns its carry (#1081). Benchmark: USDJPY bought and held. `family: yen-calm-filter`.

## The result expected, and what refutes it

Expected: turnover well under 7.4% a day, costs a smaller share of the Sharpe ratio, and a net Sharpe ratio well above 0.07.

Refuted if the net Sharpe ratio is at or below USDJPY's 0.54, or the deflated Sharpe ratio, over its family's trials, is below the harness's level. With FX costs inflated (#1189), a fair net result may be out of reach either way.
