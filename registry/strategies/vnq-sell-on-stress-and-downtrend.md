# VNQ, sold only when the VIX and its own trend both warn

## In brief

- **Claim:** Selling `VNQ` only when the VIX is high and its own trend is down beats holding it all the time.
- **Rule:** Each week, hold `VNQ` in full while `VIXCLS < 25` or its 126-day return is above 0, else bills.
- **Result:** Sharpe +0.30 against `VNQ`'s +0.36 from 2005 to 2026, with a drawdown of 47% against 73%; rejected.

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

## Results

The backtest runs from 2005-04-05 to 2026-12-24, over 5,467 trading days (`backtests/vnq-sell-on-stress-and-downtrend.json`). Returns are net of costs and before UK tax. The verdict is **rejected**, and the thesis is refuted.

| | The rule | `VNQ` held | The parent rule |
| --- | --- | --- | --- |
| Return a year | +4.5% | +6.8% | +3.5% |
| Volatility | 17.8% | 28.4% | 9.4% |
| Sharpe ratio | +0.24 | +0.36 | +0.21 |
| Sortino ratio | +0.33 | +0.52 | +0.29 |
| Largest drawdown | 50.5% | 73.5% | 21.2% |
| Time in the market | 87% | 100% | 59% |

It fails these checks:

- **Deflated Sharpe ratio:** 0.862 against the level of 0.95, over the family's 2 trials.
- **StepM:** it doesn't reject an alpha of zero.
- **Excess after costs and tax:** the monthly Sharpe ratio is 0.042 below the benchmark's (one-sided p = 0.78).
- **Drawdown:** 50.5% is over the cap of 50%.
- **Timing:** the exposure null gives p = 0.99. Random weeks out of the market did better than these weeks in 98.8% of the draws.

The alpha over the five Fama–French factors and momentum is −0.6% a year, with a standard error of 3.3%.

### Why it failed

The rule left the market 28 times, for 691 days in all. `VNQ` rose by 30% over those days, compounded. Its mean return was +0.115% a day while the rule was out, and +0.031% a day while it was in.

- **One exit paid for itself in full.** From September 2008 to May 2009 the rule was out while `VNQ` fell 43%.
- **In 2020 it left in time and came back late.** After the exit in early March, `VNQ` fell another 37% by 23 March. Then it rose 42% by the rule's return in August. So the exit saved only 10.5%.
- **Most exits lost money.** In 20 of the 28 spells, `VNQ` earned more than bills. In 2011 the rule was out twice, and missed rises of 14.5% and 12.8%. It lost 18% that year, and `VNQ` gained 8%.
- **2022 repeated it.** The rule left six times. Three exits missed rises of 4% to 8%, and the other three saved less than 4% each. It lost 36%, and `VNQ` lost 27%.

Outside 2008 and 2020, both warnings came on when the fall was mostly over. A 126-day return looks back half a year, so it also keeps the rule out for months after the low, while the VIX is still at 25 or more. The parent sold too often, and this rule comes back too late. The drawdown is smaller than `VNQ`'s, but the 2008 exit alone explains that.

The small rise in the Sharpe ratio over the parent, from +0.21 to +0.24, is too small to mean anything. So neither way of joining these two warnings times `VNQ`.

The result does suggest the opposite rule: hold *more* `VNQ` when both warnings are on. That idea comes from this same history, so it is hindsight. A test of it would need another market, or property shares from before 2004.

### What the test had to do without

- **No out-of-sample span.** The idea comes from a report that read all the data, so no day is left after the source.
- **One crisis carries the result.** `VNQ` starts in 2004, so the record holds one long property crash.
- **A late VIX.** FRED posts the VIX close after the session, so the rule acts on an older value than a trader would see. The Cboe series under `wanted` would shorten that delay, but it wouldn't fix exits that come weeks late.

No new literature issue is needed: each paper cited has a page in `docs/literature/`.

**2026-12-29:** a third trial of this family, [`vnq-vix-term-structure`](vnq-vix-term-structure.md), replaces the fixed VIX cap and 126-day return with the VIX term structure (`VIXCLS < VXVCLS`). It raises Sharpe to `+0.36` and cuts drawdown to `49.3%`, but is rejected (`p = 0.4448`, DSR `0.860`). With three trials counted, this rule's DSR falls from `0.862` to `0.811`. Its verdict doesn't change.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.50% | +5.50% |
| Sharpe ratio, net | +0.241 | +0.297 |
| Maximum drawdown | -50.5% | -47.2% |
| Costs, of capital | 39.9% | 4.6% |
| Deflated Sharpe ratio | 0.811 | 0.858 |

The verdict does not change.
