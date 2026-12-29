# Fifteen sources of return, with new listings sold short

Issue #4865. This portfolio revises [`fourteen-sources-serve-first`](fourteen-sources-serve-first.md). The sections before *The result* were written and committed before the portfolio's one test here.

## The claim

The pool has a monthly Sharpe ratio over the bills of 2.0 or more from 2018, after costs.

## The mechanism

- **One more source of return.** [`new-listings-short-drift`](../strategies/new-listings-short-drift.md) earns from the fall of new stocks in their second hundred days. In the study, its monthly returns have a correlation of -0.04 with the pool.
- **A source that is independent adds its own ratio in squares.** A pool at 1.75 and a source at 0.94 give about 2.0 at the best sizes.

## The exact rule

- **Members, risks, warm-up, budget and the member served first:** the parent's.
- **The change:** `new-listings-short-drift` joins, at a risk of 0.75% a year. Most members have that risk. No other risk was chosen for it.

## Hindsight

- **An estimate came before this thesis.** It added the study's monthly returns to the captured returns of the pool, at sizes from past returns only. It gave +2.03 from 2018, +2.09 from 2016, +1.59 from July 2021 and +1.78 from 2023. It left out what the pool pays to resize the new member. Risks from 0.5% to 1.5% gave +1.96 to +2.09 from 2018, and this spec keeps the 0.75% that was planned.
- **The new member is the fourth trial of its idea,** and it was found in a long search for a ratio of 2.0. The spec states 250 trials: the parent's 230, and 20 for the rules that the search tried since.
- **The member changed before this test.** The first version of this spec held `new-listings-short`. The harness rejected that rule in its first run, with +0.37 from 2018, because of its trading costs. The spec now holds its revision, which trades each position only twice. This change was made before the revision ran, and before this portfolio ran.
- **The members have the parent's hindsight.**

## The result expected, and what refutes it

Expected: a little less than the estimate, because the harness gave less than the study for the rights offerings. The claim is refuted if the monthly ratio from 2018 is under 2.0. The rules don't change after the test, whatever the result.
