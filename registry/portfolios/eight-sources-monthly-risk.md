# Eight sources of return, sized from monthly risk

Draw `draw-1229050706`: a revise draw for an hourly portfolio in the crypto market, on `eight-sources-past-risk`. The sections before *The result* were written and committed before the portfolio's first test.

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
