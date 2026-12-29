# Fourteen sources of return, sized from the past

Issue #4813. This portfolio revises [`eight-sources-past-risk`](eight-sources-past-risk.md). The sections before *The result* were written and committed before the portfolio's one test here.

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
