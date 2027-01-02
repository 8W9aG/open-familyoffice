# Fourteen sources of return, sized from the past

Issue #4813. This portfolio revises [`eight-sources-past-risk`](eight-sources-past-risk.md). The sections before *The result* were written and committed before the portfolio's one test here.

## In brief

- **Claim:** A pool of fourteen strategies that move little with each other has a monthly Sharpe ratio of 2.0 or more from 2018.
- **Rule:** Hold the fourteen strategies in one pool of capital, each at a target volatility of 0.75% a year, or two-thirds of that, over its volatility so far.
- **Result:** Sharpe +1.38 from 1980 to 2026, with a drawdown of 3.3%. From 2018 the monthly ratio is 1.67, under the 2.0 that it needed; candidate.

## The claim

A pool of fourteen strategies that move little with each other has a Sharpe ratio over the bills of 2.0 or more, on monthly returns from 2018, after costs.

## The mechanism

- **More separate sources.** The ratio of a pool rises with the number of its members when they move little with each other. The parent has eight. This pool has fourteen.
- **Each new source has its own payer.** Slow bookmakers pay the two betting rules. Holders in a hurry pay the closed-end fund rule. Insurers pay the catastrophe bonds, and companies that need cash soon pay the convertible bonds. Holders who sell to pay for new shares pay the two shorts.

## The exact rule

- **Members:** the parent's, with `football-odds-dispersion-22-divisions` in place of `football-odds-dispersion-named-books`, and six more. The spec lists them.
- **Risk:** 0.75% a year for each member. Company quality, futures and gold get two-thirds of that, as in the parent.
- **Sizes:** a member's size is its target over its volatility so far. It is 0 until 365 days after the first position.
- **Capital:** one pool with a budget of 100%. There are no regime gates.

## Hindsight

- **The sizes have none.** Each reads only the days before.
- **The members have it.** The search in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487) tested dozens of rules on these years, and kept those that passed. It also tried about twenty pools. The spec states 200 trials: the parent's 101, and about 100 for the rules and pools of that search.
- **The target of 0.75% was chosen in that search,** after 2% and 1%.

## The result expected, and what refutes it

The search's own model gives a monthly ratio of +2.09 from 2018, +1.85 from July 2021 and +2.01 from 2023. Two differences were known before this test, and both lower the result:

- The harness charges the US tax withheld on each fund's distributions. The model didn't.
- An earlier pool had +2.02 in the model, and +1.76 with the harness's record of one member.

The claim is refuted if the monthly ratio from 2018 is under 2.0. The rules don't change after the test, whatever the result.

## The result

**The claim is refuted.** The monthly Sharpe ratio over the bills is +1.67 from 2018, and it needed 2.0. The verdict is still paper trade, because the pool passes each check that decides the verdict.

| Monthly returns over the bills, after costs | Sharpe ratio |
| --- | --- |
| From 1991, the whole record | +1.38 |
| From 2016 | +1.75 |
| **From 2018** | **+1.67** (t 5.0) |
| From July 2021 | +1.36 |
| From 2023 | +1.63 |

| Whole record | This pool | Bills |
| --- | --- | --- |
| Return a year | 6.7% | 4.1% |
| Volatility | 1.8% | 0.4% |
| Maximum drawdown | 3.3% | 0.0% |

- **It has the best monthly ratio from 2018 of the portfolios on record.** The next one has +1.39, and `eight-sources-equal-risk` has +1.34. That comparison was made after the test, and many portfolios were compared.
- **The model was too high.** It gave +2.09. The tax on the funds' distributions, the repairs to one member's data and the harness's costs lower it. The pool also pays for each change of a member's size, and for each cut when the capital runs out. That happens in 5.5% of the periods.
- **2026 is a loss so far,** of 1.7% against the bills. Every full year from 2006 gained.
- **The deflated Sharpe ratio is 1.00,** over 200 trials.

## What it can't show

- **Not every member can trade now.** `football-pinnacle-value-all-outcomes` needs Pinnacle's prices, and its record stops in May 2025.
- **The fee to borrow a share during an offer is assumed,** at one level for all offers. A higher real fee lowers the two rights-offering members.
- **The members were chosen on these years,** as *Hindsight* says. So the ratio to expect from here is lower.

## The rerun of 2026-12-31

The harness ran the portfolio again after a correction to the data of two members (#5012). They are `closed-end-fund-discounts-within-type` and `rights-offering-funds-short`. The returns of the other members are the same as before. The verdict is the same. The monthly Sharpe ratio from 2018 went from 1.672 to 1.670, and no other ratio moved by more than 0.002. The tables above are from the first run.

A further rerun on the same day followed fixes to `RCS` and `PCM` data and persistent premiums in `fund_reads.matched` (#5105), affecting `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.670 to 1.643 from 2018, from 1.366 to 1.353 from July 2021, and from 1.632 to 1.656 from 2023.

A second rerun followed the `RCS`/`PCM` data fixes and the `fund_reads` persistent-premium change (#5105), which touch `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.670 to 1.643 from 2018, from 1.366 to 1.353 from July 2021, and from 1.632 to 1.656 from 2023.

On 2027-01-01 the harness ran the portfolio again after undoing Yahoo's ex-rights close divisions in `nav(gap)` (#5028), affecting `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.643 to 1.627 from 2018, from 1.353 to 1.348 from July 2021, and from 1.656 to 1.648 from 2023.

On 2027-01-02 the harness ran the portfolio again after the rule input `filed` stopped reading values that a company no longer files (#5136), affecting `gross-profitability-sp100`. The verdict is the same. The monthly Sharpe ratio went from 1.627 to 1.616 from 2018, from 1.348 to 1.329 from July 2021, and from 1.648 to 1.612 from 2023.

**Note, 2027-01-02 (#5044): the verdict is now "candidate".** The members were chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-29`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.
