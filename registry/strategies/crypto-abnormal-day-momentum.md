# Crypto: follow a day of abnormal return

Draw `draw-1202224751`: an explore draw for a daily strategy in the crypto market. This thesis was written before any test.

## The claim

After a day on which a coin's return is abnormal, the coin's next day moves on in the same direction. So, each day, hold BTC-USD and ETH-USD long after an abnormally high day and short after an abnormally low day, for one day, and hold bills otherwise. This rule earns more after costs than holding the two coins.

## The mechanism

Crypto has no cash flows to anchor its value, and much of its trade is by retail holders who react to news and to price. A large move draws attention, and attention brings in late buyers after a rise and forced or panicked sellers after a fall (leveraged longs liquidated on perpetual-swap venues). That flow arrives over more than one day, so the price goes on in the direction of the shock. The traders who lose to the rule are the late ones, who buy the day after a jump and sell the day after a crash, and the market makers who take the other side of that flow.

The rule is in the market only on the days after a shock. So, unlike `crypto-trend-ma`, it trades seldom, and its costs should take a smaller part of its gross return.

## The sources

- Caporale, G. M. and Plastun, A. (2020). Momentum effects in the cryptocurrency market after one-day abnormal returns. *Financial Markets and Portfolio Management*. <https://doi.org/10.1007/s11408-020-00357-1>. Its full text is behind Springer's login, and this run couldn't read it. Only its title, which states the claim, is used. Its sample end, its publication date, its threshold and its results are not checked here, so the spec gives no dates for it, and the backtest has no out-of-sample split.
- The threshold of 2 standard deviations, the 365-day window and the one-day hold are this thesis's own choices. They were not tuned.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Horizon: daily. The rule acts on each daily bar.
- Signal: `z = zscore(return(price, 1), 365)`, the last day's return as a z-score over the last 365 daily returns. A day is abnormal when `z > 2` or `z < -2`.
- Sizing: `side: sign`, equal shares. After an abnormal day it holds the coin long when `z > 2` and short when `z < -2`, to the next close. A coin with no abnormal day isn't held. With no coin held, the book is in bills.
- Benchmark: the default, 1/N of the two coins held without a rule.

## The result expected, and what refutes it

Expected: a positive mean excess return over bills after costs, and a Sharpe ratio after costs above the 1/N buy-and-hold, with a mean gross exposure near 5% and a far smaller drawdown.

Refuted if its mean return after costs on the days it holds a coin is at or below zero, or if its deflated Sharpe ratio is below the harness's level. The rule is out of the market on most days, so it may earn less in total than the coins. That alone doesn't refute the continuation, but it fails the harness's test against the benchmark.
