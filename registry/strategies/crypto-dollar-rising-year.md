# BTC and ETH unless the dollar rose over a quarter and over a year

Draw `draw-1210141235`: a revise draw (`strategies`, `crypto`, `quarterly`) of `crypto-dollar-falling-or-trend`. It is a new trial in the `crypto-dollar-falling` family. This thesis is committed before any test.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when the Federal Reserve's nominal broad dollar index (`fred` `DTWEXBGS`), as known then, fell over its last 63 daily values, **or** fell over its last 252 daily values. Hold three-month Treasury bills only when the dollar rose over both windows. The claim is that this beats `1/N` buy-and-hold of the two coins after costs and tax, on the net Sharpe ratio and on the arithmetic mean excess that `crypto-dollar-falling` and `crypto-dollar-falling-or-trend` failed.

## What failed in `crypto-dollar-falling-or-trend`

`crypto-dollar-falling-or-trend` added a second way into crypto, the coin's own 90-day return, to the parent's dollar gate. Its exposure rose from 48% to 82%, but its net Sharpe ratio fell to +0.93, below `1/N`'s +0.95, and its mean excess over `1/N` after costs and tax was −0.000143 a period. The trend gate was late. A 90-day return read at the start of a quarter is highest just after a rally, so the gate entered the quarters after a peak: 2018-Q1 (−49%), 2018-Q3 (−50%), 2019-Q3 (−30%), 2022-Q1 (−12%) and 2022-Q4 (−13%). In those quarters the dollar was rising, and the dollar gate alone had kept the parent in bills.

So the second way in must not come from the coin's own price. This revision takes it from the dollar again, on a slower window. A dollar that rose over the last quarter but is still lower than a year ago is a pause in a weak dollar, not a tightening. A dollar that rose over the quarter and over the year, as through 2018 and 2022, is a tightening. The rule goes to bills only then.

## The mechanism

- **The dollar.** A strong dollar tightens global bank leverage and risk-taking (Avdjiev, Du, Koch and Shin, 2019). Leveraged, risk-seeking buyers hold most crypto, so they sell it when dollar funding tightens.
- **Two windows.** The banks' balance sheets respond to the dollar's level over time, not only to its last quarter. A one-quarter rise after a year of decline leaves dollar funding easier than it was a year ago. So the funding channel is closed only when the dollar rose over both windows. The losers are the holders who stay in through a sustained dollar rally. The rule's gain is the bills it holds then.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The dollar mechanism. It tests no crypto rule, so the spec gets no `source` and the backtest no split by its date.
- The family's three earlier members, `crypto-dollar-falling`, `crypto-dollar-falling-or-trend` and `crypto-dollar-rising-half`, and their write-ups.
- The windows are fixed before the test, with no sweep: 63 business days of the dollar index, as in every earlier member, and 252 business days, one year of the index's daily values.

## What the dependency graph says

No research report covers `BTC-USD` or `ETH-USD` in `docs/tickers/`, so this thesis reads no edge into the two coins. The rule uses no edge from the graph: the dollar gate comes from the paper above and from the family's earlier members.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then.
- Horizon: `quarterly`.
- Family: `crypto-dollar-falling`.
- Parameters: `window: 63`, `year: 252`, `zero: 0`.
- Score: `price`.
- When: `return(series(fred.DTWEXBGS), window) < $zero or return(series(fred.DTWEXBGS), year) < $zero`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: mean gross exposure between the parent's 48% and `crypto-dollar-falling-or-trend`'s 82%, perhaps 60% to 70%. The rule should stay in bills through most of 2018 and 2022, like the parent. The net Sharpe ratio above `1/N`'s and near the parent's. The maximum drawdown smaller than `1/N`'s. The mean excess over `1/N` after costs and tax above zero.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, or if the net Sharpe ratio is below `1/N`'s. If the rule holds crypto in 2018-Q1, 2018-Q3 or 2022-Q4 and loses there, as `crypto-dollar-falling-or-trend` did, the year window does not tell a tightening from a pause.
