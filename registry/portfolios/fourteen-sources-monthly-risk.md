# Fourteen sources of return, sized from monthly risk

Draw `draw-0102074610`: a revise draw for an hourly portfolio in the commodities market, on [`fourteen-sources-serve-first`](fourteen-sources-serve-first.md). The sections before *The result* were written and committed before the portfolio's first test.

## In brief

- **Claim:** A pool whose sizes read 30-day risk has a higher monthly Sharpe ratio from 2018 than its parent, whose sizes read daily risk.
- **Rule:** Hold the parent's fourteen strategies at the parent's target risks, each sized by the volatility of its 30-day returns so far.
- **Result:** Sharpe +1.29 from 1980 to 2026, with a drawdown of 3.7%. From 2018 the monthly ratio is 1.53, against 1.60 for the parent on the same data; candidate.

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

## The result

**The claim is refuted.** The monthly Sharpe ratio over the bills from 2018 is +1.53. The parent, run again at the same time on the same data and code, has +1.60. The verdict is **candidate**, as the parent's is.

| Monthly returns over the bills, after costs | This pool | The parent, run again | Difference |
| --- | --- | --- | --- |
| From 1991 | +1.33 | +1.35 | -0.02 (-0.08 to +0.04) |
| From 2010 | +1.61 | +1.68 | -0.07 (-0.15 to +0.01) |
| From 2016 | +1.62 | +1.70 | -0.08 (-0.17 to +0.02) |
| **From 2018** | **+1.53** (t 4.6) | **+1.60** | **-0.07** (-0.16 to +0.04) |
| From July 2021 | +1.21 | +1.31 | -0.10 (-0.19 to +0.02) |
| From 2023 | +1.54 | +1.57 | -0.03 (-0.11 to +0.05) |

Each interval is a 95% interval of the difference, from a paired block bootstrap with blocks of three months. The spans overlap, so they aren't separate proofs. No interval leaves out zero, so the test doesn't show that the change does harm. It shows no gain.

| Whole record, daily returns | This pool | The parent, run again |
| --- | --- | --- |
| Return a year | 6.6% | 6.7% |
| Volatility | 1.8% | 1.7% |
| Sharpe ratio | +1.29 | +1.36 |
| Maximum drawdown | 3.7% | 3.2% |
| Periods in which the capital ran out | 4.3% | 5.5% |

**The mechanism is half right, so by its own test it is refuted.** The capital ran out less often. But the two sizes that had to fall did not both fall. From 2018, the closed-end fund rule's mean size is 3% smaller, and that of the catastrophe bond funds is 7% larger. Each size reads the member's whole past, not only the years since 2018 that I had looked at. The catastrophe bond funds' size is smaller only at the end of the run, at 0.146 against 0.158.

**Where the return went.** This table estimates each member's part since 2018 as its size times its return over the bills. It leaves out the cuts when the capital is short, and the cost of a change of size.

| Member | Mean size against the parent's | Change in return a year |
| --- | --- | --- |
| Crypto timing | 0.74 times | -0.19% |
| Rights offerings, funds sold short | 0.93 times | -0.09% |
| Catastrophe bond funds | 1.07 times | -0.06% |
| High-yield bond fund | 0.68 times | -0.02% |
| Rights offerings, companies sold short | 1.17 times | +0.12% |
| The nine others, together | | +0.09% |

- **A run of gains counts as risk.** Crypto timing holds a trend, so its 30-day returns vary more than its daily ones say. It gets a quarter less money, and it has one of the two highest Sharpe ratios of the fourteen since 2018.
- **The freed risk went to a weaker member.** The rule that sells companies short in rights offerings has a 30-day risk below its daily risk. It gets 17% more, and its Sharpe ratio is 0.43.
- **The high-yield fund did what the thesis said.** Its size fell by a third at almost no cost. That is the one member for which a lagged price was known to be the cause.
- **A change in size during the years can cost return.** The catastrophe bond funds have a larger mean size and a smaller return, because the size was smaller in their best years.

**The expectations.** I expected a change between -0.05 and +0.10, and it was -0.07. I expected a lower volatility, and it is slightly higher. The verdict is as expected.

**The older pool gave the same answer.** In `eight-sources-monthly-risk`, the same change lost 0.04 from 2016. Two pools now show no gain in recent years from 30-day risk.

## How the test ran

- **The time of the data** is 2026-12-29T15:51:21 UTC, which is that of `fifteen-sources-new-listings`. Both pools used it.
- **Eleven price sleeves were reused.** Another run had made them with the correction to short dividends (#5170). Each one agrees with its strategy's own record to within 0.002% on every shared day. I ran one of them, `rights-offering-funds-short`, again from the start, and its returns and exposures were identical.
- **The parent's ratio is lower than its record says.** Its record on the day of this test gives 1.70 from 2018, and the run here gives 1.60. The record is older than that correction. Issue #5184 reruns the parent.

## What it can't show

It has the limits of its parent. One member needs Pinnacle's prices, whose record stops in May 2025. The fee to borrow a share during a rights offering is assumed. The cash from a short sale earns the bill rate here, which a small account doesn't get (#5183). Each member pays fees as if it had USD 100,000 (#5184). The last two make both pools look better than they are. The members were chosen on these years, so the ratio to expect from here is lower.
