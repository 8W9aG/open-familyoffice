# Eight sources of return, sized from the past

Issue #3668. This portfolio revises `eight-sources-equal-risk`. The sections before *The result* were written and committed before the portfolio's one test.

## In brief

- **Claim:** Most of the Sharpe ratio of the eight-source pool doesn't need sizes that know the future.
- **Rule:** Hold the same eight strategies, each at a target volatility of 2% a year, or two-thirds of that, over its volatility so far.
- **Result:** Sharpe +1.42 from 1990 to 2026, below its parent's, with a maximum drawdown of 7.3%; paper trade.

## The claim

Most of the Sharpe ratio of `eight-sources-equal-risk` doesn't need sizes that know the future. With each member sized from its own past only, the pool still passes every check of the verdict.

## The mechanism

- **Volatility persists.** A strategy's past volatility predicts its later volatility much better than its past return predicts its later return. So a size from the past is close to the size from the whole record, after a warm-up.
- **The eight sources are the same.** They move little with each other, and the pool earns from that. The sizes only share out the risk.

## The exact rule

- The members, the budget of 100% of the capital and the pool's rule are those of `eight-sources-equal-risk`. There are no regime gates.
- A member's target volatility is 2% a year. Company quality, futures and gold get two-thirds of that.
- A member's size is its target over its volatility so far. The volatility is of its daily returns over the bills, from its first position to the day before the day on which the period starts.
- The size is 0 until 365 days after the first position. The member's share stays in bills until then.
- A new size takes effect only when it is more than 5% away from the size in use. The pool pays the venue's cost of the money that each change moves.

## Hindsight

- **The sizes have none.** A test changes later returns and checks that no earlier size changes.
- **The members still have it.** They are the parent's eight, chosen with their records known. The search states 101 trials: the parent's 100, and this one.
- **An estimate came before this thesis.** The paper on the parent rebuilt the pool from its members' daily returns, with no scale-down and no costs. With this rule, its Sharpe ratio fell from 1.60 to 1.41 over the full run, from 1.64 to 1.54 from 2016, and from 1.11 to 0.94 from July 2021.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills of about 1.4 over the full run, and a verdict of paper trade. The maximum drawdown should be a little deeper than the parent's 7.2%. A young strategy can have a calm first year, and then its size is too large.

The claim is refuted if the Sharpe ratio is below 0.80, half of the parent's, or if a check of the verdict fails. The comparison runs both pools on the same data, at the same time and with the same code. The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting eight-sources-past-risk --as-of 2026-12-19T01:53:45.872555+00:00`, which is the time of the parent's record. There was one run. The record has 63,069 periods, from 1990-10-02 to 2026-12-19. The verdict is **paper trade**.

I ran the parent again on the same data, at the same time and with the same code. It gave its recorded Sharpe ratio of 1.60. The table compares the two runs, net of costs.

| | Sizes from the past | The parent |
|---|---:|---:|
| Return a year | +8.1% | +9.2% |
| Volatility a year | 3.5% | 3.8% |
| Sharpe ratio over bills | +1.42 | +1.60 |
| Maximum drawdown | 7.3% | 7.2% |
| Periods in which the pool was scaled down | 5.6% | 6.8% |
| Deflated Sharpe ratio | 1.00, over 101 trials | 1.00, over 100 trials |

This table gives the Sharpe ratio over bills by day. The interval is a 95% interval of the difference, from a paired block bootstrap with blocks of 63 days.

| Period | Sizes from the past | The parent | Difference |
|---|---:|---:|---:|
| Full run | +1.43 | +1.60 | -0.17 (-0.28 to -0.07) |
| 1990 to 1999 | +1.19 | +1.41 | -0.22 (-0.67 to +0.28) |
| 2000 to 2015 | +1.60 | +1.80 | -0.20 (-0.37 to -0.03) |
| 2016 to 2026 | +1.52 | +1.61 | -0.09 (-0.23 to +0.04) |
| July 2021 to 2026, with all eight sources | +1.00 | +1.18 | -0.18 (-0.37 to -0.04) |

**The claim holds.** The hindsight in the sizes gave 0.18 of the parent's 1.60, or about a ninth. The pool passes every check of the verdict without it. The result is close to the 1.41 that the paper's rebuild estimated.

**What the hindsight was worth.** The gap has two parts: the warm-up year of each member, and the sizes themselves. [The paper](../../papers/eight-sources-past-risk/README.md) measures the split on daily returns (#3755). The sizes give 0.08 of the gap of 0.17, and the warm-up year gives 0.09.

- **The sizes start far from the final ones.** The first size of the football bets is 0.13, and the parent's is 0.22. The first size of crypto timing is 0.059, and the parent's is 0.039. So the past can give a size that is too small or too large.
- **Most sizes settle near the parent's.** At the end of the run, each size is within 6% of the parent's.

**What weakens the result.**

- **The members still have hindsight.** They were chosen with these years known, and this test doesn't change that.
- **The pool is not clearly better than one member.** From 2016, its Sharpe ratio of 1.52 is about that of `crypto-dollar-falling`, at 1.49. With all eight sources, its 1.00 is below the 1.13 of `kalshi-gdp-stock-quarter`.
- **High-yield bonds still carry the most.** They give 39% of the return over bills and 33% of the risk.
- **The football member still fails two checks.** Its forecasts are worse than the closing odds. These checks don't decide the portfolio's verdict.

## What would change this

The parent is the portfolio that the hourly tick paper trades. This one can't be paper traded yet, because the paper records are too short to size from (#3754). Expect the parent's live Sharpe ratio to be nearer to this record than to its own. Its paper is [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md).

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.3548 to 0.2452, with a one-sided p-value of 0.0002. The verdict is still "paper trade". The returns in the record and in the text above stay before tax.

**Note, 2026-12-31 (#4834): the verdict is now "candidate".** The members are the parent's, chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-19`, as the parent's does. The verdict can't be above candidate until the returns after that day pass the checks on their own. No other check changed, and the returns are the same.
