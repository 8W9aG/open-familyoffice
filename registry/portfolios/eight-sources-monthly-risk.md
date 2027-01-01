# Eight sources of return, sized from monthly risk

Draw `draw-1229050706`: a revise draw for an hourly portfolio in the crypto market, on `eight-sources-past-risk`. The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** The eight-source pool keeps its monthly Sharpe ratio when its sizes read 30-day risk, which a lagged price can't hide.
- **Rule:** Hold the same eight sources, each at its target volatility over the volatility of its 30-day returns so far.
- **Result:** Sharpe +1.39 from 1990 to 2026, a little below its parent's, with a maximum drawdown of 6.8%; candidate.

## What this revises

`eight-sources-past-risk` sizes each member by the volatility of its daily returns so far. The next revision, `eight-sources-traded-bonds`, found what that misses. The bond member holds VWEHX, a mutual fund whose price can lag its bonds. From August 2008, its volatility is 2.9% a year from daily returns and 4.3% from monthly ones. So its bet was larger than its size said: 22% of the pool's risk by day, and 36% by month. That is above the third that `eight-sources-equal-risk` set as its limit.

`eight-sources-traded-bonds` changed the member, and its claim was refuted. This portfolio keeps the member and changes the measure of risk. Every size reads returns over 30 days in place of returns over one day.

## The claim

A pool whose sizes read 30-day risk keeps the monthly Sharpe ratio of `eight-sources-past-risk`, and no member gives more than a third of its monthly risk.

## The mechanism

- **A lagged price hides risk by day, not by month.** When a price takes days to reach its value, one day's return holds only part of the move. The returns are then correlated from day to day. The variance of a 30-day return includes that correlation, so it shows the whole move.
- **The same holds for a trend.** A member whose gains and losses come in runs, such as crypto timing, has more risk over a month than its daily volatility says. Its size falls too.
- **An equal share of the true risk spreads the bets.** When the members move little together, equal risk is close to the best mix if their Sharpe ratios are alike. The investor who gains is the one who doesn't lean on one source by mistake.

**The case against.** The bond member has earned the most of the eight. A smaller size for it can lower the return by more than it lowers the risk. Also, a 30-day return gives about 12 separate values in the first year, so the first sizes are noisier than those from daily returns.

## The sources

- Lo (2002), `docs/literature/statistics-of-sharpe-ratios.md`: returns that are correlated over time make a figure annualised from short periods wrong. The paper's rule for a sum of returns over several periods is the one that this size uses.
- [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md), this project's paper on the portfolio that this one changes. Its data ends on 2026-12-19.

No source tests this pool, so there is no split at a source's date.

## What the dependency graph says

The change is to the sizes. It uses no edge of the graph, and the eight members are as they were.

## The exact rule

- **Members, targets, warm-up and budget:** those of `eight-sources-past-risk`. The target is a volatility of 2% a year, and two-thirds of that for company quality, futures and gold. A member has no size until 365 days after its first position. The budget is 100% of the capital. There are no regime gates.
- **The volatility.** On each calendar day from the member's first position, take the sum of its returns over the bills in the last 30 calendar days. A day with no return counts as zero. The first sum is on the 30th day. The variance of these overlapping sums, times 365.25 / 30, is the variance a year.
- **The correction for overlap.** With `T` days so far, the variance is divided by `1 - 30/T`. Overlapping sums from a short record understate the variance without it.
- **No hindsight.** A period reads only the days before the day on which it starts, as in the parent.
- **The band.** A new size takes effect only when it is more than 5% away from the size in use. The pool pays the cost of each change.
- **The search:** 103 trials. They are the 102 of `eight-sources-traded-bonds`, and this one.
- **Only 30 days is tried.** It is the nearest whole number of days to the month that the test reads.

The pool's grammar can't state this yet. A field `risk_days` adds it, in a pull request of its own that lands first.

## Hindsight

- **The change was chosen with one result known.** I had read that the bond member gives 36% of the old pool's monthly risk, and that its monthly volatility is higher. So a lower share for it is close to certain. The Sharpe ratio is the open question.
- **The members were chosen with their records known**, as the parent's write-up says.
- **I had seen no return of this pool**, and no estimate of it.

## The result expected, and what refutes it

The comparison reads `eight-sources-past-risk` on the same data, at the same time and with the same code. It uses monthly returns over the bills, net of costs. The first span is the full run, from the first full month in which both pools have a size. The second starts in August 2008, as in `eight-sources-traded-bonds`.

Expected: a monthly Sharpe ratio within 0.05 of the parent's, a daily one below it, a lower volatility, and a verdict of paper trade.

- **The claim is refuted** if the monthly Sharpe ratio over the full run is below that of `eight-sources-past-risk`.
- **The mechanism is refuted** if a member gives more than a third of the pool's monthly risk from August 2008.

The rules don't change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting eight-sources-monthly-risk --as-of 2026-12-19T01:53:45.872555+00:00`, which is the time of the parent's record. The record has 63,085 periods, from 1990-10-02 to 2026-12-19. Its returns are net of costs and before UK tax. The verdict is **candidate**.

**A correction to the spec after the first run.** The first run gave the verdict "paper trade". But the spec did not say that the members were chosen by their results, as the registry's rule asks (#4253). The sections above say that they were. So I set `chosen_by_results: 2026-12-19`, the date of the choice, and ran it again. The returns are the same, and the verdict can't be above candidate. The parent's spec is older than that rule and does not set the date, so its label is not comparable with this one.

I ran `eight-sources-past-risk` again on the same data, at the same time and with the same code. It gave its record exactly. The table compares the two from November 1991, the first full month in which both pools have a size.

| November 1991 to December 2026 | This pool | `eight-sources-past-risk` |
|---|---:|---:|
| Monthly Sharpe ratio over bills | +1.26 | +1.25 |
| Daily Sharpe ratio over bills | +1.42 | +1.44 |
| Return over bills a year | +5.0% | +5.4% |
| Volatility a year, from monthly returns | 3.9% | 4.3% |
| Maximum drawdown | 7.1% | 7.3% |
| The bond member's share of the monthly risk | 33.4% | 45.5% |
| The same from August 2008 | 23.6% | 36.3% |

**The claim holds, by a margin that proves little.** The monthly Sharpe ratio is 1.264 against 1.247. The gap of 0.02 can't be told from zero.

This table splits the monthly Sharpe ratio. The interval is a 95% interval of the difference, from a paired block bootstrap with blocks of three months. The spans overlap.

| Period | This pool | `eight-sources-past-risk` | Difference |
|---|---:|---:|---:|
| Full run | +1.26 | +1.25 | +0.02 (-0.03 to +0.07) |
| November 1991 to 1999 | +0.86 | +0.85 | +0.02 (-0.11 to +0.11) |
| 2000 to 2015 | +1.37 | +1.30 | +0.07 (+0.01 to +0.14) |
| 2016 to 2026 | +1.41 | +1.45 | -0.04 (-0.13 to +0.04) |
| August 2008 to 2026 | +1.57 | +1.60 | -0.03 (-0.10 to +0.04) |
| July 2021 to 2026, with nearly all eight sources | +0.95 | +0.96 | -0.01 (-0.09 to +0.06) |

**The gain is from 2000 to 2015 only.** In that span the old pool leaned most on the bond fund, with 61% of its monthly risk. This pool has 47%. On each of the later spans, this pool is slightly behind.

**The mechanism holds, on the span that the thesis set.** From August 2008, no member gives more than a third of the monthly risk. The largest is the bond member, at 23.6%.

- **Over the full run, the bond member is at the limit.** It gives 33.4%, just above a third. It was the pool's only member until 2001, so no size rule could spread the risk then.
- **The bond fund's size fell most.** At the end of the run it is 0.48, against 0.67 in the old pool. Crypto timing fell from 0.037 to 0.030, so its gains and losses also come in runs.
- **Some sizes rose.** The stock position before Fed statements went from 0.85 to 0.96, and company quality from 0.078 to 0.084. Their 30-day risk is lower than their daily risk says.
- **The pool ran short of capital less often.** It scaled its members down in 2.0% of periods, against 5.6%.

**The expectations.** The monthly ratio is within 0.05 of the parent's, the daily one is below it, and the volatility is lower, as expected. I expected a verdict of paper trade, and that was wrong because of the rule above.

## What weakens the result

- **It earns less.** The return over bills is 0.4 points a year lower. The investor gets a pool that is less exposed to one lagged price, not a better return for the risk.
- **The members have hindsight.** They were chosen with these years known, and this test doesn't change that.
- **The changes of size cost more.** They cost 0.62% of the capital in total over the run, against 0.44%.
- **The first sizes rest on little data.** One year holds about 12 separate returns of 30 days.
- **The football member still fails two checks.** Its forecasts are worse than the closing odds. These checks don't decide the verdict.

## What would change this

Use 30-day risk for a pool with a member whose price lags, because it stops one source from taking more risk than its target says. Don't expect a higher Sharpe ratio from it. Later returns must pass the checks alone before the verdict can rise.

## What it had to do without

- **A traded price of high-yield bonds before 2007.** With one, the test could compare the fund's 30-day risk with the risk of its bonds. `hyg-lending-standards` already lists an index under `wanted`, so this spec adds none.

## Literature

The thesis cites one paper, and `docs/literature/` has its review. So I opened no literature issue. I also looked for Getmansky, Lo and Makarov (2004) on smoothed returns, but its pages refused my requests. The thesis doesn't rest on it.
