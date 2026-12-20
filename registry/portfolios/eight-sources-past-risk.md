# Eight sources of return, sized from the past

Issue #3668. This portfolio revises `eight-sources-equal-risk`. The sections before *The result* were written and committed before the portfolio's one test.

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
