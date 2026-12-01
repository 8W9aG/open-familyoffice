# Crypto trend: price over its 20-day moving average

Draw `draw-1201215456`: an explore draw for a daily strategy in the crypto market. This thesis was written before any test.

## The claim

Each day, hold BTC-USD and ETH-USD where the coin's close is above the mean of its last 20 daily closes. Hold bills otherwise. This rule earns more after costs than holding the two coins, because it is out of the market in most long declines.

## The mechanism

A coin has no cash flows to value, so its holders learn its value slowly, from the prices of the past. Detzel, Liu, Strauss, Zhou and Zhu (2021) give an equilibrium model in which this learning makes the ratio of the price to its moving average forecast returns. They find that such ratios forecast daily bitcoin returns in sample and out of sample. The traders who lose to the rule are the ones who buy late into a rise, or hold through a decline, because they update their view of the value slowly.

Crypto declines are long and deep: bitcoin fell about 80% in 2018 and about 75% in 2022. A trend rule that is out of the market for most of such a decline gives up less than the coin does.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. Its full text is paywalled (403 from Wiley and SSRN), so only its citation and its abstract's claim, as indexed by RePEc, were read. Its exact windows and results are not checked here.
- The 20-day window is this thesis's own choice. It is about one month of daily bars, and it was not tuned. It differs from `crypto-momentum`, which holds a coin on the sign of its 7-day return and acts weekly.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Horizon: daily. The rule acts on each daily bar.
- Signal: hold a coin when its close is above `mean(price, window)`, with `window: 20`.
- Sizing: equal shares of the coins held, long only. With one coin held, it has the whole book. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above the 1/N buy-and-hold, with a smaller drawdown, and a mean gross exposure near 55%.

Refuted if its mean excess return over the benchmark after costs and tax is at or below zero, or if its deflated Sharpe ratio is below the harness's level. A daily rule trades often, so its costs may take a large part of its gross return. That result would also refute it as a strategy to trade.
