# Pools of the strongest strategies, or of offsetting ones (#2268)

Can a pool chosen from the whole registry earn more than its members? This study tries two rules. One holds the strongest strategies. The other combines strategies whose risks offset. Each rule reads only the past, and is scored on the year after its choice. It read the records on 2026-12-19, and ran no new backtest.

## Decisions

**Neither rule works, so no portfolio goes in the registry.** From 2008 to 2026, the pool of the 10 strongest has a Sharpe ratio of 0.57 a year. The pool of 10 offsetting strategies has 0.34. SPY held has 0.63. The plan on #2268 set two tests before the run, and both pools fail both:

| Test | Needed | Strongest | Offsetting |
| --- | --- | --- | --- |
| Deflated Sharpe ratio (DSR) over the 12 trials | 0.95 | 0.83 | 0.48 |
| Share of 200 random pools that it beats | 95% | 82.5% | 34% |

**"Offsetting" isn't better than "strongest".** Its Sharpe ratio is lower by 0.24 a year, with an error of 0.22. The paired bootstrap gives p = 0.30, so the data don't separate the two.

**Choosing adds nothing that we can measure.** Every candidate at inverse volatility gives 0.56, with about half the drawdown of the 10 strongest.

## The method

`scripts/pool_selection_study.py` reads each strategy's daily return over the bills and its exposure from `backtests/`. Controls are left out. 770 strategies have the data, and 14 don't (#3571).

- **The choice.** On each 1 January from 2008 to 2026, a rule chooses from the days before. A candidate needs 156 weeks of history and 26 active weeks in the last 156. It also needs a period in the last 28 days and a positive mean. There are 153 to 358 candidates a year.
- **Strongest.** The top *k* by the z-score of the probabilistic Sharpe ratio, on at most 260 weeks.
- **Offsetting.** It adds the strategy that most raises the Sharpe ratio of the equal-risk pool, up to *k*. This is the pool score of [soundness.md](../soundness.md) §6 (S2) when risk binds. The correlations are shrunk by Ledoit and Wolf's method.
- **The pool.** Past data scale it to 10% volatility a year. The members share one budget of capital, with a cap of 1. A change of size on 1 January pays 10 bp of the capital moved.
- **The trials.** *k* is 5, 10 or 20, and the weights are inverse volatility or HRP. That makes 12 trials. The plan named *k* = 10 at inverse volatility as the primary pair.

Each figure is over the bills, after each strategy's own costs. The Sharpe ratio comes from weekly returns. One standard error is about 0.22 a year.

## The pools

| Pool | Sharpe a year | Mean a year | Volatility | Max drawdown | Mean capital in use |
| --- | --- | --- | --- | --- | --- |
| **Strongest 10, inverse volatility** | 0.57 | 5.3% | 9.0% | 34% | 56% |
| Strongest 5, inverse volatility | 0.52 | 5.3% | 9.9% | 45% | 48% |
| Strongest 20, inverse volatility | 0.55 | 5.0% | 8.9% | 28% | 66% |
| Strongest 5, HRP | 0.18 | 3.0% | 16.0% | 64% | 41% |
| Strongest 10, HRP | 0.08 | 1.2% | 15.3% | 63% | 50% |
| Strongest 20, HRP | 0.12 | 1.2% | 10.0% | 43% | 63% |
| **Offsetting 10, inverse volatility** | 0.34 | 3.5% | 10.1% | 32% | 91% |
| Offsetting 5, inverse volatility | 0.44 | 5.0% | 11.1% | 49% | 68% |
| Offsetting 20, inverse volatility | 0.44 | 4.4% | 9.3% | 21% | 97% |
| Offsetting 5, HRP | 0.02 | 0.4% | 14.9% | 64% | 57% |
| Offsetting 10, HRP | 0.04 | 0.5% | 15.0% | 59% | 82% |
| Offsetting 20, HRP | 0.29 | 5.9% | 18.8% | 28% | 92% |
| Best single strategy | 0.53 | 4.7% | 8.3% | 32% | 29% |
| Every candidate, inverse volatility | 0.56 | 3.5% | 6.2% | 16% | 98% |
| Random 10, the median of 200 pools | 0.41 | | | | |
| SPY held | 0.63 | 10.5% | 18.4% | 53% | |

- **HRP is worse than inverse volatility in all six pairs.**
- **The probability of backtest overfitting (PBO)** is 0.45 for the strongest, 0.55 for the offsetting and 0.70 for both families. At 0.5, the best trial in sample is no better than the median out of sample.
- **The DSR over the whole registry is near 0 for both pools.** It counts 727 strategies. It stays near 0 with a variance that resists outliers.
- **The last year was bad for both.** In 2026 the strongest pool lost 31% and the offsetting pool 27%, in summed returns. Crypto rules that had led for years fell, and `kalshi-gdp-nowcast` was held at 2 to 4 times its own size.

## Other terms

These runs check the result. None was a candidate for the choice.

| Run | Strongest 10 | Offsetting 10 | Every candidate |
| --- | --- | --- | --- |
| As planned | 0.57 | 0.34 | 0.56 |
| A cap of 3 on capital | 0.63 | 0.61 | not run |
| No cost to move capital | 0.58 | 0.35 | not run |
| Published only | 0.32 | 0.25 | 0.44 |

- **The cap costs the offsetting pool more.** Its members are in calmer markets, such as bonds and currencies, so it needs more capital for the same risk. With a cap of 3 the two rules are level. That pool ran at 16.8% volatility, against a target of 10%.
- **Published only** lets a strategy be chosen only after its source's date. Every figure falls. So part of the main result is hindsight.

## The correlation map

430 of the 770 strategies earned more than the bills. Their pairs with at least 156 shared weeks are:

| Pairs in which both earn | Pairs | Median correlation | Within 0.1 of zero | At or below −0.1 |
| --- | --- | --- | --- | --- |
| All | 81,557 | 0.05 | 47,668 | 2,825 |
| In one market | 10,442 | 0.42 | 2,546 | 272 |
| In two markets | 71,115 | 0.04 | 45,122 | 2,553 |

- **Most pairs across markets are close to unrelated. Few offset each other.** Only 3.5% of the pairs are at −0.1 or below.
- **The most negative correlations of event strategies aren't reliable.** `football-relegation-desired-result` and `kalshi-gdp-financial-conditions-downside` show −0.61 over 284 weeks. Without their 2 largest weeks, it is 0.00. `kalshi-fed-doubt-bill-lead` and `kalshi-fed-final-week-favourites` go from −0.83 to −0.10.
- **Some are real.** `commodities-unless-unemployment-jumps` and `commodity-etf-low-volatility` show −0.66, and −0.64 without those weeks.

## What limits this

- **The registry was written in 2026.** A past-only choice still picks among rules that were designed with the history known. So these figures are too high, not too low.
- **A strategy that seldom trades looks calm.** Its idle weeks lower its volatility, so inverse volatility gives it a large size. That is how `kalshi-gdp-nowcast` got 4 times its own size.
- **No netting.** The records keep no positions. Members that trade the same instrument in opposite directions both pay costs.
- **One year at a time.** Another frequency or window would be another trial, so none was run.

The data is in [strongest-or-offsetting.json](strongest-or-offsetting.json). A climbed pool with its members fixed is #3485.
