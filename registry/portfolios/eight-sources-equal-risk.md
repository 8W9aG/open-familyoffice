# Eight sources of return at equal risk

Issue #3575. The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** Eight sources of return that move little with each other, at equal risk in one pool of capital, beat the best of them alone.
- **Rule:** Hold one strategy from each source, sized to 2% volatility a year, or two-thirds of that for the three that overlap, with no leverage.
- **Result:** Sharpe +1.59 from 1990 to 2026, with a maximum drawdown of 7.1%; paper trade.

## The claim

Each source pays a modest return for its own reason. Their bad weeks fall at different times. So the pool's Sharpe ratio over bills is above the best member's on the same periods.

## The mechanism

- **Little overlap.** In the records, the weekly returns from 2016 of sports bets, prediction markets and Fed days have correlations with every other source between -0.07 and +0.07. The largest overlaps are company quality with futures (0.58) and futures with gold (0.57).
- **Overlap persists, and past returns don't.** Over the 84 passing strategies with enough data, a strategy's correlation with the pool in 2016 to 2021 predicts the same figure in 2021 to 2026 (0.80). Its Sharpe ratio does not (-0.27). So the members are sized by risk, not by past return.
- **Shared capital.** Fed days, sports bets and prediction markets hold little capital most of the time. The pool lends that capital to the other members.

## The exact rule

- One strategy from each source, by its own spec: `crypto-dollar-falling`, `kalshi-gdp-stock-quarter`, `football-odds-dispersion-named-books`, `gross-profitability-sp100`, `pre-fomc-drift-hourly`, `vwehx-lending-standards`, `futures-risk-parity-commodities-vol-target` and `gold-real-yield-shock-exit`.
- A member's size is 2% divided by the yearly volatility in its own record. Company quality, futures and gold get two-thirds of that, so the three together hold two shares of the risk.
- The members share a budget of 100% of the capital. When they ask for more, each is scaled down pro rata. Idle capital is in bills.
- There are no regime gates.

## Hindsight

- **The members were chosen with their records known.** Each was a candidate or a paper trade. The search states 100 trials, the number of strategies that were not rejected, with the variance of their Sharpe ratios.
- **A first look came before this thesis.** On weekly returns at equal risk, with no shared pool and no limit on overlap, the same eight gave a Sharpe ratio of 1.46 from 2016. So this is not a blind test.
- **The sizes know the future volatility.** Each size reads the strategy's whole record.

## The result expected, and what refutes it

Expected: a Sharpe ratio from 2016 a little below 1.46, and a volatility of 5% to 7% a year once every member has data. Crypto starts in 2015 and the Kalshi contracts start in 2021, so the early years hold fewer sources.

The claim is refuted if the pool's Sharpe ratio is not above its best member's on the same periods. The mechanism is refuted if one member gives more than a third of the pool's risk. The portfolio is not a candidate unless it passes the deflated Sharpe ratio check. The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting eight-sources-equal-risk`. The record has 63,085 periods, from 1990-10-02 to 2026-12-19. The verdict is **paper trade**.

| | The portfolio, net of costs |
|---|---:|
| Return a year | +9.3% |
| Volatility a year | 3.8% |
| Sharpe ratio over bills | +1.60 |
| Maximum drawdown | 7.2% |
| Mean gross exposure | 63.8% |
| Deflated Sharpe ratio, over 100 trials | 1.00 |

**There were two runs.** In the first run, the Kalshi strategy never traded, because the store had no trades of its markets (#3576). That run also gave paper trade, with a Sharpe ratio of 1.53. I repaired the data and ran it again. No member, size or other rule changed between the runs.

This table splits the returns over bills by day.

| Period | Sharpe ratio | Excess return a year |
|---|---:|---:|
| 2000 to 2015 | +1.79 | +7.4% |
| 2016 to 2026 | +1.62 | +7.8% |
| July 2021 to 2026, with all eight sources | +1.19 | +5.7% |

**The claim holds in the backtest.** From 2016, the pool's Sharpe ratio of 1.62 is a little above its best member's, `crypto-dollar-falling`, at 1.50. The volatility of 4.8% is just below the 5% to 7% that I expected. No member gives more than a third of the risk, but `vwehx-lending-standards` is close, at 30%.

**What weakens the result.**

- **The members were chosen with hindsight.** Each had already passed its own test on these years. The 100 trials count the choice among strategies that passed. They don't count every strategy that was ever tried.
- **High-yield bonds carry the most.** They give 37% of the return and 30% of the risk. Their own Sharpe ratio is only 0.28 from 2016. The series is a mutual fund's daily price, which can lag its bonds. A lag makes the volatility look lower than it is.
- **The football bets may not scale.** They return 22% of the stakes and 13% of the pool's return. Bookmakers limit accounts that win. The model's forecasts are also worse than the closing odds, and the pool fails those two checks.
- **A crash hits most sources together.** From 2020-02-17 to 2020-03-23 the pool fell 7.3% against bills. It did not fall in the crisis of 2008.

**Each member matches its own backtest.** The weekly returns in this run have a correlation of 0.998 or more with those of each member's own record from 2016.

## What would change this

Paper trading gives returns that nobody has seen. After about six months, compare the costs, the fills and the overlap with this record. After a year, compare the returns. The Sharpe ratio will then still have a standard error of about 1. The portfolio is `live` from 2026-12-20: the hourly tick paper trades it, with no real money (#3481).

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.4013 to 0.2790, with a one-sided p-value of 0.0002. The run is also the first with price impact (#3492), which lowers the return a year from 9.25% to 9.22%. The verdict is still "paper trade". The returns in the record and in the text above stay before tax.

**Note, 2026-12-29 (#4663): the company quality member keeps a known fault.** `gross-profitability-sp100` takes only a part of the cost of some companies, so it held UNH, HAL and FDX by an error (#1886). [`gross-profitability-sp100-full-cost`](../strategies/gross-profitability-sp100-full-cost.md) corrects the measure. The maintainer decided on 2026-12-28 to keep the first strategy in this portfolio, because a change of member would change a running paper trade. On the days that both records share, the corrected strategy returned 1.5% a year less, with a t-statistic of −0.9, so the data can't tell the two apart. At this member's size of 0.077, that gap is about 0.1% a year of the pool. This is an estimate: no portfolio with the corrected strategy was tested.

**Note, 2026-12-31 (#4834): the verdict is now "candidate".** The members were chosen with their records known, but the spec is older than the rule for that case (#4253), so it didn't say so. It now sets `chosen_by_results: 2026-12-19`, the day the members were registered together. The verdict can't be above candidate until the returns after that day pass the checks on their own. No other check changed, and the returns are the same. The maintainer decided on 2026-12-30 that the portfolio stays live. A portfolio with a lower Sharpe ratio doesn't replace it because of this label.
