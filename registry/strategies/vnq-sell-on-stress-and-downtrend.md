# VNQ, sold only when the VIX and its own trend both warn

## Claim

Holding `VNQ` in full, except in weeks when the VIX is at 25 or more and `VNQ`'s own 126-day return is not positive, earns a higher Sharpe ratio than holding `VNQ` all the time.

This is a revision of [`vnq-vix-calm-regime-trend`](vnq-vix-calm-regime-trend.md), and the second trial of its family. That rule had a Sharpe ratio of +0.21 against `VNQ`'s +0.36. It held `VNQ` only when the VIX was below 25 *and* the trend was up, so either warning alone was enough to sell. It was in the market 59% of the time, and a 12% volatility target cut its mean exposure to 46%. Its return in the market was no better than on random days (exposure-null p = 0.83).

The revision changes two things, and both follow from that failure:

- **Both warnings are needed to sell, not one.** A falling trend in a calm market is often a slow, rate-driven dip that recovers. A high VIX with a rising trend is often a recovery.
- **No volatility target.** The position is all of the book or none of it. So the test is of the timing alone, and the rule doesn't trade each week to resize.

The levels stay the parent's: a VIX of 25, and 126 days. No other values were tried.

## Mechanism

A fund of listed property companies falls hardest when lenders pull back. Leveraged owners then sell into a market with few buyers. Such a spell shows in both series: the price of insurance on shares is high, and property shares have already fallen for months. One of the two alone is weaker evidence. An investor who sells on one warning pays the spread, misses the property dividends, and buys back higher.

The rule earns money if panics last for weeks after both warnings are on. The losers are holders who must sell late in such a spell, because of margin, redemptions or a risk limit. The rule loses when a panic ends fast. Then both warnings are still on while the price recovers.

## Sources

- **Main source: `VNQ`'s research report** ([`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md), `data_through: 2026-12-24`). Section 4 gives `VNQ`'s mean daily return in four market conditions, which a model makes from the VIX and the yield curve. It is +0.102% and +0.030% in the two calmer conditions, and −0.334% and −0.090% in the two most stressed. The report read the whole history, so this idea carries hindsight. The spec's `sample_end` is the report's last day, and the backtest has no out-of-sample span.
- **The parent's result** was also read before this thesis was written. It covers the same years.
- [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md): taking less risk after high volatility raises the Sharpe ratio of the US market. The sample ends in 2015.
- [Cederburg et al. (2020)](../../docs/literature/volatility-managed-portfolios-reply.md) disagree: built in real time, the gain mostly goes away. This is the main reason to doubt the thesis.
- [Moskowitz, Ooi and Pedersen (2012)](../../docs/literature/time-series-momentum.md): the sign of the past year's return predicts the next month in 58 futures. Their factor lost sharply from March to May 2009, as the crisis ended. That is the fast recovery that would hurt this rule.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): the worst years of property shares came in recessions with falling yields, not when yields rose.

**The dependency graph:** the report records no usable edge for `VNQ`, so the thesis uses none.

## Rule

At the start of each week:

1. Read the last VIX close that FRED has posted (`VIXCLS`) and `VNQ`'s return over its last 126 trading days.
2. Hold `VNQ` with the whole book if the VIX is below 25 or the return is above 0.
3. Otherwise hold three-month Treasury bills.

The benchmark is `VNQ` bought and held.

## Expected and refutation

Expected: a Sharpe ratio of about +0.45, a drawdown well below the 73% of `VNQ`, and time in the market of about 85%.

The thesis is refuted if the Sharpe ratio after costs is not above `VNQ`'s. It is also refuted if the time in the market is no better than random timing with the same exposure (exposure-null p above 0.05). A deflated Sharpe ratio under 0.95 or a StepM that doesn't reject also leaves it rejected.
