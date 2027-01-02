# Fourteen sources of return, with the dearest member served first

Issue #4859. This portfolio revises [`fourteen-sources-past-risk`](fourteen-sources-past-risk.md). The sections before *The result* were written and committed before the portfolio's one test here.

## In brief

- **Claim:** A pool that serves its dearest member first has a higher monthly Sharpe ratio from 2018 than its parent's 1.67.
- **Rule:** Hold the parent's fourteen strategies at the parent's sizes, and give capital to the closed-end fund rule before the others.
- **Result:** Sharpe +1.43 from 1980 to 2026, with a drawdown of 3.2%. From 2018 the monthly ratio is 1.75, against the parent's 1.67; candidate.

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

## The result

**The claim holds.** The monthly Sharpe ratio over the bills is +1.75 from 2018, and the parent has +1.67. The verdict is paper trade, as the parent's is.

| Monthly returns over the bills, after costs | This pool | The parent |
| --- | --- | --- |
| From 1991 | +1.42 | +1.38 |
| From 2016 | +1.85 | +1.75 |
| **From 2018** | **+1.75** (t 5.3) | **+1.67** (t 5.0) |
| From July 2021 | +1.45 | +1.36 |
| From 2023 | +1.73 | +1.63 |

| Whole record | This pool | The parent |
| --- | --- | --- |
| Return a year | 6.8% | 6.7% |
| Volatility | 1.7% | 1.8% |
| Maximum drawdown | 3.2% | 3.3% |

- **The estimate was right to two decimals in each period,** because it used the inputs of the parent's own run.
- **It is a saving, not a new source of return.** The gain is 0.08, which is far inside the error of one ratio over nine years. But the two pools hold the same members, so the difference comes from the charges and not from luck in the returns.
- **The goal of 2.0 is not met.**
- **The deflated Sharpe ratio is 1.00,** over 230 trials.

## What it can't show

It has the limits of its parent. One member needs Pinnacle's prices, whose record stops in May 2025. The fee to borrow a share during a rights offering is assumed. The members were chosen on these years, so the ratio to expect from here is lower.

## The rerun of 2026-12-31

The harness ran the portfolio again after a correction to the data of two members (#5012). They are `closed-end-fund-discounts-within-type` and `rights-offering-funds-short`. The returns of the other members are the same as before. The verdict is the same. The monthly Sharpe ratio from 2018 went from 1.754 to 1.753, and no other ratio moved by more than 0.002. The tables above are from the first run.

A further rerun on the same day followed fixes to `RCS` and `PCM` data and persistent premiums in `fund_reads.matched` (#5105), affecting `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.753 to 1.727 from 2018, from 1.456 to 1.439 from July 2021, and from 1.731 to 1.743 from 2023.

A second rerun followed the `RCS`/`PCM` data fixes and the `fund_reads` persistent-premium change (#5105), which touch `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.753 to 1.727 from 2018, from 1.456 to 1.439 from July 2021, and from 1.731 to 1.743 from 2023.

On 2027-01-01 the harness ran the portfolio again after undoing Yahoo's ex-rights close divisions in `nav(gap)` (#5028), affecting `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.727 to 1.706 from 2018, from 1.439 to 1.432 from July 2021, and from 1.743 to 1.733 from 2023.

On 2027-01-02 the harness ran the portfolio again after the rule input `filed` stopped reading values that a company no longer files (#5136), affecting `gross-profitability-sp100`. The verdict is the same. The monthly Sharpe ratio went from 1.706 to 1.697 from 2018, from 1.432 to 1.415 from July 2021, and from 1.733 to 1.698 from 2023.

**Note, 2027-01-02 (#5044): the verdict is now "candidate".** The members are the parent's, chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-29`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.
