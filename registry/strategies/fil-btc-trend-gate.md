# Filecoin while bitcoin is above its 50-day mean

Draw `draw-1209065328`: an explore draw for a daily strategy in the crypto market. The draw suggested FIL-USD, which no strategy trades yet. This thesis was written before any test.

## The claim

Each day, hold FIL-USD while BTC-USD's close is above the mean of its last 50 daily closes. Hold bills otherwise. This rule earns more after costs than holding FIL-USD, because it is out of the coin in most of the long crypto declines.

## The mechanism

An altcoin such as Filecoin moves mostly with the crypto market. Liu, Tsyvinski and Wu (2022) find that one market factor carries most of the variation of coin returns, and bitcoin is most of that market. So the market's trend decides most of an altcoin's path, and the altcoin's own idiosyncratic moves add noise to a trend read on its own price. Bitcoin's price is the cleanest reading of the market's trend: it is the deepest market, and the most watched.

A coin has no cash flows to value, so its holders learn its value slowly, from past prices. Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which this slow learning makes the ratio of the price to its moving average forecast returns, and find that it does for bitcoin. If the market's trend carries over to the coins that move with it, the altcoin's holders who hold through a market decline, or buy late into a rise, lose to the rule.

Altcoin declines are deeper than bitcoin's: Filecoin fell more than 95% from its 2021 high. A gate that is out of the coin for most of such a decline gives up much less than the coin.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there. It tests bitcoin's own trend, not a gate on another coin.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It supports the market factor, not the rule.
- The 50-day window is this thesis's own choice, not tuned. It is longer than the 20 days of `crypto-trend-ma`, whose costs took its edge, so it should switch less often.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`.
- Benchmark: buy and hold FIL-USD.

## The result expected, and what refutes it

Expected: a higher Sharpe ratio than buying and holding FIL-USD, and a much smaller drawdown. FIL-USD's own Sharpe ratio is likely below zero over its short history, so the rule's absolute Sharpe ratio may be low too.

Refuted if the rule's Sharpe ratio after costs isn't above FIL-USD's, or if its drawdown isn't clearly smaller.
