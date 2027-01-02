# Fifteen sources of return, with new listings sold short

Issue #4865. This portfolio revises [`fourteen-sources-serve-first`](fourteen-sources-serve-first.md). The sections before *The result* were written and committed before the portfolio's one test here.

## In brief

- **Claim:** A pool that adds new listings sold short has a monthly Sharpe ratio of 2.0 or more from 2018.
- **Rule:** Hold the parent's fourteen strategies, and add a short position in each new stock from day 100 to day 200.
- **Result:** Sharpe +1.32 from 1980 to 2026, with a drawdown of 3.8%. From 2018 the monthly ratio was 1.85 in the first run and is 1.70 now, under the 2.0 claimed; candidate.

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

## The result

**The claim is refuted.** The monthly Sharpe ratio over the bills is +1.85 from 2018, and the claim needs 2.0. The parent has +1.75. The verdict is paper trade, as the parent's is.

| Monthly returns over the bills, after costs | This pool | The parent |
| --- | --- | --- |
| From 1991 | +1.45 | +1.42 |
| From 2010 | +1.86 | +1.81 |
| From 2016 | +1.94 | +1.85 |
| **From 2018** | **+1.85** (t 5.5) | **+1.75** (t 5.3) |
| From July 2021 | +1.42 | +1.45 |
| From 2023 | +1.65 | +1.73 |

| Whole record, daily returns | This pool | The parent |
| --- | --- | --- |
| Return a year | 6.8% | 6.8% |
| Volatility | 1.8% | 1.7% |
| Sharpe ratio | +1.39 | +1.43 |
| Maximum drawdown | 3.8% | 3.2% |

- **The gain is small and isn't steady.** It is 0.10 from 2018, but the pool is behind its parent from July 2021 and from 2023. The daily ratio and the drawdown are also worse. The gain is far inside the error of one ratio over nine years.
- **2026 paid almost nothing.** The pool made 0.1% over the bills in 2026, and its parent lost 1.4%.
- **The harness gave less than the estimate.** With the returns of the member's own run, the estimate was +1.96. The estimate left out what the pool pays to resize the member. It also left out the minimum commission of USD 1, which is dear for a position of about USD 250.
- **The deflated Sharpe ratio is 1.00,** over 250 trials.

## What it can't show

It has the limits of its parent. The fee to borrow a new stock is an estimate from option prices, and a stock with no options is left out. The spread of each new stock is fitted to the SEC's spreads of 2013. The members were chosen on these years, so the ratio to expect from here is lower.

## The rerun of 2026-12-31

The harness ran the portfolio again after a correction to the data of two members (#5012). They are `closed-end-fund-discounts-within-type` and `rights-offering-funds-short`. The returns of the other members are the same as before. The verdict is the same. The monthly Sharpe ratio from 2018 is still 1.847, and no other ratio moved by more than 0.002. The tables above are from the first run.

A further rerun on the same day followed fixes to `RCS` and `PCM` data and persistent premiums in `fund_reads.matched` (#5105), affecting `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.847 to 1.828 from 2018, from 1.428 to 1.415 from July 2021, and from 1.651 to 1.668 from 2023.

On 2027-01-01 the harness ran the portfolio again after undoing Yahoo's ex-rights close divisions in `nav(gap)` (#5028), affecting `closed-end-fund-discounts-within-type`. The verdict is the same. The monthly Sharpe ratio went from 1.828 to 1.819 from 2018, from 1.415 to 1.426 from July 2021, and from 1.668 to 1.671 from 2023.

On 2027-01-02 the harness ran the portfolio again after the rule input `filed` stopped reading values that a company no longer files (#5136), affecting `gross-profitability-sp100`. The verdict is the same. The monthly Sharpe ratio went from 1.819 to 1.811 from 2018, from 1.426 to 1.409 from July 2021, and from 1.671 to 1.638 from 2023.

**Note, 2027-01-02 (#5044): the verdict is now "candidate".** The members were chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-29`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.

Later on 2027-01-02 the harness ran the portfolio again with two corrections. The verdict is the same.

- **The basket (#5221):** 72 old companies left `new-listings`, which `new-listings-short-drift` trades.
- **The dividends (#5170):** a short now pays the whole of each dividend. This moves that member, `closed-end-fund-discounts-within-type` and `rights-offering-funds-short`.

| Monthly returns over the bills | From 2018 | From July 2021 | From 2023 |
| --- | --- | --- | --- |
| Before | +1.811 | +1.409 | +1.638 |
| With the new basket | +1.800 | +1.417 | +1.638 |
| With the new basket and the whole dividends | +1.703 | +1.309 | +1.511 |

So nearly all of the fall comes from the dividends. The fees are still those of a member with USD 100,000 of its own, so the ratios are too good until #5184 lands.
