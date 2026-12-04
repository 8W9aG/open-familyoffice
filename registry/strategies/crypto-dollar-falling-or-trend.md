# BTC and ETH in quarters after the dollar falls or the coin rises

Draw `draw-1204095412`: a revise draw (`strategies`, `crypto`, `quarterly`) of `crypto-dollar-falling`. It is a new trial in that family. This thesis is committed before any test.

## The claim

At the start of each quarter, hold each of `BTC-USD` and `ETH-USD` when the Federal Reserve's nominal broad dollar index (`fred` `DTWEXBGS`) fell over its last 63 daily values, as known then, **or** when the coin's own return over the last 90 days is above zero. Hold three-month Treasury bills only when both say no: the dollar rose and the coin fell. The claim is that this beats `1/N` buy-and-hold of the two coins after costs and tax, also on the arithmetic mean excess that `crypto-dollar-falling` failed.

## What failed in `crypto-dollar-falling`

`crypto-dollar-falling` is a candidate with a Sharpe ratio of +1.39, but its mean excess over `1/N` after costs and tax was −0.000115 a period, which was the first refutation that its thesis set. It held the coins in only about half of the quarters (48% mean gross exposure). It missed strong quarters in which the dollar rose but crypto was already in a rally, such as 2015-Q4 (+82%), 2020-Q2 (+42%), 2023-Q4 (+57%) and 2026-Q3 (+43%). So it got about half of crypto's high arithmetic mean.

This revision keeps the dollar gate and adds a second way in. The rule goes to bills only in quarters when both the funding signal and the coin's own trend are negative, such as 2018 and 2022. It should hold more of the time, and so keep more of the arithmetic mean, but still avoid the worst quarters.

## The mechanism

- **The dollar.** A strong dollar tightens global bank leverage and risk-taking (Avdjiev, Du, Koch and Shin, 2019). Leveraged, risk-seeking buyers hold most crypto, so they sell it when dollar funding tightens.
- **The coin's own trend.** Crypto returns continue at horizons of weeks to months, from investor attention and slow adoption (Liu and Tsyvinski, 2021). A rally that is driven by crypto's own demand can continue while the dollar rises.
- **Both negative.** When funding tightens and the coin already falls, no buyer group supports the price. The losers are the holders who stay in through these quarters. The rule's gain is the bills it holds then.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The dollar mechanism. It tests no crypto rule.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727. Time-series momentum in crypto. It tests no rule that combines momentum with the dollar, so the spec gets no `source` and the backtest no split by its date.
- The parent unit, `crypto-dollar-falling`, and its write-up.
- The windows are fixed before the test, with no sweep: 63 business days of the dollar index as in the parent, and 90 calendar days of the coin's price, which is one quarter of crypto's seven-day trading and the lookback of `crypto-momentum-90d`.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then.
- Horizon: `quarterly`.
- Family: `crypto-dollar-falling`.
- Parameters: `window: 63`, `trend: 90`, `zero: 0`.
- Score: `price`.
- When: `return(series(fred.DTWEXBGS), window) < $zero or return(price, trend) > $zero`, for each coin.
- Sizing: `weights: equal`, `side: long`. Bills for a coin when its gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: mean gross exposure well above the parent's 48%, perhaps 65% to 75%. The net Sharpe ratio above `1/N`'s and near the parent's. The maximum drawdown smaller than `1/N`'s. The mean excess over `1/N` after costs and tax above zero.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, as for the parent, or if the net Sharpe ratio is below `1/N`'s. If the Sharpe ratio falls below the parent's +1.39 while the excess stays at or below zero, the second way in only added risk.
