# Filecoin while both bitcoin and Filecoin are above their 50-day means

Draw `draw-1210050716`: a revise draw for a daily strategy in the crypto market, on `fil-btc-trend-gate`. This is a new trial in that unit's family. This thesis was written before any test.

## The claim

Each day, hold FIL-USD only while BTC-USD's close is above the mean of its last 50 daily closes and FIL-USD's own close is above the mean of its last 50 daily closes. Hold bills otherwise. This rule earns more after costs than holding FIL-USD, and its drawdown is clearly smaller than the coin's and than `fil-btc-trend-gate`'s.

## What failed in the unit it revises

`fil-btc-trend-gate` held FIL-USD whenever bitcoin was above its 50-day mean. Its Sharpe ratio was +0.15 against the coin's -0.10, but its drawdown was 98% against the coin's 99.8%, and it was rejected. Its write-up found the cause: Filecoin fell through many bitcoin rallies after 2021, so the gate on bitcoin's trend kept the book in a coin with its own long decline. The market factor didn't carry this coin's path.

This revision adds a second condition that reads the coin's own trend. The book holds Filecoin only when the market and the coin both rise. In a bitcoin rally that Filecoin doesn't join, the coin's price stays below its own mean, and the book stays in bills.

## The mechanism

Liu, Tsyvinski and Wu (2022) find that one market factor carries most of the variation of coin returns, and that coins also show time-series momentum of their own. Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which holders of an asset with hard-to-value fundamentals learn its value slowly from past prices, so that the price over its moving average forecasts returns. Filecoin has no cash flows to value either, so the same slow learning applies to its own price, not only to bitcoin's.

The market gate keeps the book out in crypto-wide declines. The coin's own gate keeps the book out while the coin falls on its own news, such as token unlocks and the supply that miners sell. The holders who keep the coin through its own decline lose to the rule.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there, as for the revised unit.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It supports the market factor and coin momentum, not this rule.
- The 50-day window is kept from the revised unit, not tuned, so that the only change is the second condition.

## What the dependency graph says

FIL-USD is not a member of the dependency graph (build of 2026-12-08), and it has no ticker report in `docs/tickers/`. So the thesis uses no graph edges.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, and FIL-USD's close is above the mean of its last 50 daily closes, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`, for both means.
- Family: `fil-btc-trend-gate`.
- Benchmark: buy and hold FIL-USD.

## The result expected, and what refutes it

Expected: a Sharpe ratio above FIL-USD's and above `fil-btc-trend-gate`'s +0.15, and a drawdown clearly smaller than both, as the book is out of the coin for most of its own decline after 2021. The book holds the coin on fewer days, so its costs may still take much of its edge.

Refuted if the rule's Sharpe ratio after costs isn't above FIL-USD's, or if its largest drawdown isn't clearly smaller than the coin's 99.8%, for example not below 90%.
