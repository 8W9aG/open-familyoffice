# Fourteen sources of return, sized from monthly risk

Draw `draw-0102074610`: a revise draw for an hourly portfolio in the commodities market, on [`fourteen-sources-serve-first`](fourteen-sources-serve-first.md). The sections before *The result* were written and committed before the portfolio's first test.

## What this revises

The parent's monthly Sharpe ratio over the bills from 2018 is 1.70 in its newest record, under the search's goal of 2.0. It has two weaknesses that one change can address:

- **Its sizes read daily risk, but the goal reads monthly risk.** Several members hold funds whose prices lag their assets. Since 2018, the catastrophe bond funds have 1.37 times as much volatility in monthly returns as in daily ones. The closed-end fund rule has 1.15 times, and the two betting rules have 1.16 and 1.24 times. So their bets are larger than their sizes say.
- **Its capital runs out.** The funds with low daily volatility ask for the most capital. The pool then cuts the other members to serve them.

## The claim

A pool of the same fourteen strategies has a higher monthly Sharpe ratio over the bills from 2018 when its sizes read 30-day risk in place of daily risk.

## The mechanism

- **A lagged price hides risk by day, not by month.** When a price takes days to reach its value, one day's return holds only part of the move. A 30-day return holds nearly all of it.
- **Equal true risk is the better mix.** When members move little together and have similar Sharpe ratios, equal risk is close to the best mix. Daily risk gives the lagged members more than their share.
- **Smaller sizes free capital.** A smaller size for the lagged funds leaves more of the capital for the members that the pool cuts.

Nobody loses to this rule. It changes the mix of sources that have their own payers, which the parent's write-up names.

**The case against.** [`eight-sources-monthly-risk`](eight-sources-monthly-risk.md) made the same change to an older pool of eight. Its monthly ratio rose by 0.02 over the full run, but fell by 0.04 from 2016. Also, the closed-end fund rule has the highest ratio of the fourteen since 2018, and this change makes it smaller.

## The sources

- Lo (2002), `docs/literature/statistics-of-sharpe-ratios.md`: a figure annualised from short periods is wrong when returns are correlated over time.
- Getmansky, Lo and Makarov (2004), *An Econometric Model of Serial Correlation and Illiquidity in Hedge Fund Returns*. Its abstract says that the reported returns of illiquid portfolios are smoother than the true ones, which understates volatility. I read only the abstract, which doesn't give the sample's dates.

Neither source tests this pool, so there is no split at a source's date.

## What the dependency graph says

The change is to the sizes. It uses no edge of the graph, and the fourteen members are as they were.

## The exact rule

- **Members, risks, warm-up, budget and the member served first:** the parent's.
- **The change:** `risk_days: 30`. A member's size is its target over the volatility of its returns summed over 30 calendar days, in overlapping windows up to the day before. The band of 5% and the cost of each change are the parent's.
- **Only 30 days is tried.** It is the value that `eight-sources-monthly-risk` set, and the nearest whole number of days to the month that the test reads.

## Hindsight

- **The members have the parent's hindsight.** They were chosen with their records known, so the spec keeps `chosen_by_results: 2026-12-29`.
- **The change was chosen after a look at the parent's record.** I computed each member's daily and monthly volatility and its Sharpe ratio since 2018. So I know which sizes will fall. I made no estimate of this pool's ratio before this thesis.
- **The search counts 251 trials:** the 250 of `fifteen-sources-new-listings`, and this one.

## The result expected, and what refutes it

The parent's record on main is older than a correction to the dividends that a short pays (#5170). So the comparison is with the parent run again on the same data, at the same time and with the same code.

Expected: a change between -0.05 and +0.10 in the monthly ratio from 2018, a lower volatility, and a verdict of candidate. The goal of 2.0 isn't expected to be met.

- **The claim is refuted** if the monthly ratio from 2018 is not above that of the parent's run.
- **The mechanism is refuted** if the pool's capital runs out as often as in the parent's run, or if the sizes of the catastrophe bond funds and the closed-end fund rule don't fall.

The rules don't change after the test, whatever the result.
