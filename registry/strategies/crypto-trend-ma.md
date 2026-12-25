# Crypto trend: price over its 20-day moving average

Draw `draw-1201215456`: an explore draw for a daily strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** A coin above its moving average keeps rising, so a trend filter beats holding both coins.
- **Rule:** Each day, hold each of BTC-USD and ETH-USD while its close is above its 20-day mean, in equal shares, else bills.
- **Result:** Sharpe -0.39 against the benchmark's +1.01 from 2015 to 2026, with a drawdown of 100% against 91%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-trend-ma`, on Yahoo Finance's daily bars from 2014-09-18 to 2026-12-01 (4,458 periods), with idle cash at FRED's three-month bill rate and UK tax. ETH-USD's bars start in 2017, so BTC-USD trades alone before then.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.981 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over the benchmark after costs and tax is −0.001873 a period.

| Metric | Strategy, net | 1/N buy and hold |
| --- | --- | --- |
| Total | +742.3% | +13,089.4% |
| A year | +19.1% | +49.2% |
| Volatility | 51.7% | 65.8% |
| Sharpe ratio | +0.60 | +0.94 |
| Max drawdown | −87.0% | −83.4% |

Mean gross exposure was 58.8%, and turnover was 15.5% a rebalance. Costs, summed over the run as a share of capital, were 6,403.5%. They take 94% of the Sharpe ratio before costs, which is far over Carver's limit of a third.

**The thesis did not hold.** It expected more than buy-and-hold after costs, and a smaller drawdown. The rule earned less than half the coins' yearly return, and its drawdown was deeper, at −87.0% against −83.4%. Its Sharpe ratio is positive, and the DSR passes, so the rule's return isn't zero. But it doesn't beat holding the two coins, which is the refutation the thesis stated. The cause is the daily rebalance: a close that crosses its 20-day mean back and forth trades on each cross, and the costs of those trades eat most of what the trend gives.

## What it did without

- **The paper.** The full text of Detzel et al. (2021) is paywalled, so its windows and its costs weren't read. #1064 asks for it.
- **A survivor sample.** BTC and ETH are the two coins that survived and grew most. Yahoo's data drops dead coins, so the benchmark is too high as well as the strategy.
- **Regulated venues.** Yahoo's crypto prices are a composite of unregulated exchanges, where much of the volume can be wash trades.
- **A band.** The rule has no band around the mean, so it trades on every cross. A band, or a weekly horizon, is the obvious revision, and it would be a new trial in this family.

## Literature issues opened

- #1064: Detzel, Liu, Strauss, Zhou & Zhu (2021), *Financial Management*.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-08-10, not 2014-10-08. The Sharpe ratio went from -0.44 to -0.30. The verdict doesn't change: rejected.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −0.39 to −0.37, and the largest drawdown stays at 99.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
