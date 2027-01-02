# Closed-end funds cheap and dear against their own type

## In brief

- **Claim:** a closed-end fund that is cheap for itself, next to funds of its own type, beats one that is dear for itself.
- **Rule:** each week it buys the cheapest fifth of each type and sells short the dearest fifth, with half of the gross on each side.
- **Result:** 4.6% a year against bills' 4.1% from 1980 to 2026, with a drawdown of 5.7%, and no positions before November 1999; paper trade.

## The claim

A closed-end fund has a fixed number of shares, so its price can differ from its net asset value. The gap tends to return to its own normal level. So a fund that is cheap for itself, next to funds of the same type, should beat one that is dear for itself.

## The mechanism

Private investors hold most of these funds, and they sell in a hurry when a payout is cut or a market falls. Few professionals trade against them, because the funds are small and costly to short. The seller who can't wait pays the buyer who can. The comparison within a type removes the bet between markets, such as bonds against stocks.

## The sources

- Pontiff (1995) finds that funds at a discount earn more than funds at a premium.
- Patro, Piccotti and Wu (2017) trade the return of each fund's gap to its own mean. The page read for this work gives no last day of their data, so the record is split at the publication year.
- The dependency graph is not used. It has no series of a fund's net asset value.

## The rule

The rule is C5 of the study of closed-end fund discounts in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487), with no change.

- **Funds:** the 220 in the basket [`closed-end-funds`](../baskets/closed-end-funds.yaml).
- **Score:** the log of the price over the net asset value, less its mean over 252 days, over its standard deviation in those days.
- **Type:** the one of SPY, MUB, HYG, LQD, EEM, XLE, VNQ and PFF with which the fund's net asset value has the highest correlation, on 50 weekly returns. It is set at each month's first week-end. A type needs 8 funds.
- **Book:** in each type, buy the lowest fifth and sell short the highest fifth. Close a position when its score crosses the type's middle.
- **Sizes:** each side has half of the gross. A fund that stays in the book trades only when its weight is more than half of its target away from it.
- **Costs:** each fund's measured spread, its own borrow fee, and the broker's commission with its USD 1 minimum. The square-root law gives the price impact.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a Sharpe ratio of about +1.0 since 2004 at USD 100,000, on monthly returns, and about 0 from 2023. The study's own model gives +1.02 and +0.06 at that size.
- **Refuted:** when the return over bills is not above 0 by two standard errors.
- **The years are not new.** The rule was chosen after four others on the same years, and the harness counts none of them. So a pass here confirms the arithmetic and the costs. It is not fresh evidence for the idea.

## The result

The harness ran the rule at USD 100,000. It ran twice, with the same rule. The first run had faulty data for nine funds, as the section below explains. These are the figures of the second run. The verdict is **paper trade**: the record lists each check. The record starts in 1980, but the first position is in November 1999. The years before it are bills, so they pull the record's ratio down.

| | Record | Bills |
| --- | --- | --- |
| Return a year | 5.0% | 4.1% |
| Volatility | 1.7% | 0.3% |
| Sharpe ratio over bills, from 1980 | +0.51 | |
| Maximum drawdown | 5.4% | 0.0% |

These are the monthly figures over bills, beside those of the study's own model at the same size, on the same corrected data.

| Monthly Sharpe ratio | Harness | t | Return over bills, a year | Study's model |
| --- | --- | --- | --- | --- |
| From March 2004 | +0.89 | 4.2 | 1.8% | +1.02 |
| From 2018 | +1.26 | 3.8 | 2.4% | +1.11 |
| From July 2021 | +1.37 | 3.2 | 2.7% | +1.03 |
| From 2023 | +0.57 | 1.0 | 0.9% | +0.18 |

**The thesis is not refuted.** The return over bills is above 0 by more than two standard errors. The figure since 2004 is a little under the one expected, and the figure from 2023 is above it. The two series have a monthly correlation of 0.87. What makes the difference between them was not traced.

- **After the source:** the monthly ratio is +0.66 from March 2004 to the end of 2017, and +1.26 after it. The record's own split starts in 1980, so its first part has 20 years with no position.
- **Costs:** they take 30% of the Sharpe ratio before costs.
- **Three years matter:** 2008, 2009 and 2022 give 25 of the 42 points of return over bills since 2004. The rule lost money in 2005, 2006, 2011, 2017 and 2025.
- **The market explains little of it:** the loading on the stock market is 0.01, and the alpha is 0.7% a year on six factors, over the whole record.

## The correction between the two runs

Some funds consolidated their shares, for example one new share for ten old ones. Yahoo then put only part of the fund's history on the new share basis.

- **Prices:** those of DHY and IGR before 2026 were on the old basis. This gave them false gains of 905% and 201% on 2 January 2026.
- **Net asset values:** those of nine funds, with DHY and IGR among them, were on the old basis before the consolidation.

The correction puts each series on one basis. The first run had a monthly ratio of +0.85 from March 2004 and +1.14 from 2018, with the same verdict. So the correction changes the result little.

## The value of the rights

On 2026-12-31 the harness ran the rule again, because the data had three more faults (#5012). The verdict is the same, and the ratio from 2018 went from +1.265 to +1.264.

- **Rights:** when a fund sells rights, its price falls by the right's value, and a holder doesn't lose that part. Yahoo's closes of nine funds did not count it: `BHK`, `BIT`, `BKT`, `BUI`, `HYT`, `NHS`, `SCD`, `TYG` and `UTF`. The value was 0.4% to 2.9% of the price.
- **`SCD`:** two of its payouts were missing, and two of its net asset values were false.

One fault is left (#5028). For some other funds, the gap to the net asset value is too wide before the day of the right.

## Missing payouts, false net asset values, and persistent premiums

On 2026-12-31 the harness ran the rule again after fixing `RCS`, `PCM`, and persistent premiums in `fund_reads.matched` (#5105). The verdict is still "paper trade". The daily Sharpe ratio over bills went from +0.49 to +0.51, the monthly ratio from March 2004 went from +0.870 to +0.891, the ratio from 2018 went from +1.264 to +1.255, and the ratio from 2023 went from +0.516 to +0.567.

- **Missing payouts:** added ten 1994–1995 `RCS` payouts from SEC Form NSAR-B plus the missing 2022-12-09 payouts for `RCS` and `PCM`.
- **False net asset values:** left out 2026-12-07 for `XRCSX` and `XPCMX`.
- **Persistent premiums:** `fund_reads.matched` now keeps a net asset value outside `WIDEST` when it moved by no more than `WIDEST` from the last true value, so persistent premiums such as `GUT`, `PHK`, `RCS`, and `GGT` are no longer frozen.

## Yahoo-divided rights in `nav(gap)`

On 2027-01-01 the harness ran the rule again after undoing Yahoo's ex-rights close divisions in `nav(gap)` for 13 funds whose net asset values Yahoo did not scale (`ACP`, `AVK`, `BST`, `CLM`, `CRF`, `GAB`, `GGT`, `GGZ`, `GLV`, `GUT`, `JRI`, `NRO` and `UTG`), and auditing the remaining 126 funds in `closed-end-funds` against Alpha Vantage (none needed `RIGHTS`) (#5028). The verdict is still "paper trade". The daily Sharpe ratio over bills went from +0.511 to +0.503, the monthly ratio from March 2004 went from +0.891 to +0.876, the ratio from 2018 went from +1.255 to +1.198, the ratio from July 2021 went from +1.367 to +1.375, and the ratio from 2023 went from +0.567 to +0.589.

## What weakens it

- **The years are not new.** Four other rules were tried on them first. The record's deflated Sharpe ratio counts one trial, so it is too kind.
- **From 2023 it is not above 0 by two standard errors.**
- **Survivorship:** the funds are those that still trade in December 2026. The record's own check passes, because it looks only for a ticker that leaves the list.
- **Days with large moves:** about a third of the days have a price move that the data check flags in at least one fund. Those days give 39 of the 42 points since 2004. Many of them are days of market stress, such as March 2020. The largest gains are not the whole of it: without the 20 best and the 20 worst days, the ratio since 2004 is +0.90.
- **Borrow fees:** one day's fees stand in for every year. Five funds were not on the broker's list, so they have the mean of the others. Their shares may not have been there to borrow.
- **Tax:** the record is before tax, because the tax rules here don't cover short positions. Gains on these funds are taken as capital gains. A few funds have a planned end date, and that could make them offshore funds for UK tax.
- **Fills:** the volume cap cut many orders in BHV and NMT.

## What it means for the portfolio

The study's best portfolio, P18, had a monthly Sharpe ratio of +1.82 from 2018 with its own model of this rule at USD 100,000. With the harness's record in its place, it has **+1.76**. So the portfolio is still below its goal of 2.0. The rule's own ratio from 2018 is a little higher here. But its months are less opposed to those of the other members (a correlation of -0.13, not -0.23), and its past volatility gives it a smaller size.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **paper trade**. The return a year went from +5.00% to +4.61%, and the daily Sharpe ratio over bills went from +0.503 to +0.282. The monthly ratio went from +1.198 to +0.861 from 2018, and from +0.589 to +0.174 from 2023. The figures above, other than those in the summary, are from earlier runs.
