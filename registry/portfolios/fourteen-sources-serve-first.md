# Fourteen sources of return, with the dearest member served first

Issue #4859. This portfolio revises [`fourteen-sources-past-risk`](fourteen-sources-past-risk.md). The sections before *The result* were written and committed before the portfolio's one test here.

## The claim

The pool has a higher monthly Sharpe ratio over the bills from 2018 than its parent, which has 1.67. The reason is that it pays less to change the sizes of its members.

## The mechanism

- **The capital runs out.** The parent has 98% of its capital in use on the median day. When a member starts to trade, the pool cuts every member that starts a period at that time by the same share. Later it raises them again.
- **One member pays for most of it.** `closed-end-fund-discounts-within-type` holds more than a hundred funds, and each fill has a minimum commission of USD 1. Since 2018, the pool changed its size about 50 times a year. It paid 0.25% a year for that, of the 0.43% that all changes cost.
- **The others are cheap to cut.** Most of them hold a few funds or futures, or bets, which cost nothing to resize.

## The exact rule

- **Members, risks, warm-up and budget:** the parent's.
- **The change:** the pool serves `closed-end-fund-discounts-within-type` first. The others share what it leaves, pro rata.

## Hindsight

- **The member was chosen by its cost.** It paid the most in the parent's run. No other member was tried as the first one.
- **An estimate came before this thesis.** It used the inputs of the parent's official run, with this change. It gave +1.75 from 2018, +1.85 from 2016, +1.45 from July 2021 and +1.73 from 2023. The charges fell from 0.43% to 0.21% a year. So this isn't a blind test, and the result adds no new proof of the members.
- **The members have the parent's hindsight.** The spec states 230 trials: the parent's 200, and 30 for the rules that the search tried since.

## The result expected, and what refutes it

Expected: the estimate's numbers. The harness runs the same pool on the same data.

The claim is refuted if the monthly ratio from 2018 is not above the parent's 1.67. The search's goal of 2.0 isn't expected to be met. The rules don't change after the test, whatever the result.
