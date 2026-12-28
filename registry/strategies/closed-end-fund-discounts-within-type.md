# Closed-end funds cheap and dear against their own type

## The claim

A closed-end fund has a fixed number of shares, so its price can differ from its net asset value. The gap tends to return to its own normal level. So a fund that is cheap for itself, next to funds of the same type, should beat one that is dear for itself.

## The mechanism

Private investors hold most of these funds, and they sell in a hurry when a payout is cut or a market falls. Few professionals trade against them, because the funds are small and costly to short. The seller who can't wait pays the buyer who can. The comparison within a type removes the bet between markets, such as bonds against stocks.

## The sources

- Pontiff (1995) finds that funds at a discount earn more than funds at a premium.
- Patro, Piccotti and Wu (2017) trade the return of each fund's gap to its own mean. The page read for this work gives no last day of their data, so the record is split at the publication year.
- The dependency graph is not used. It has no series of a fund's net asset value.

## The rule

The rule is C5 of [`closed-end-fund-discounts.md`](../../docs/analyses/closed-end-fund-discounts.md), with no change.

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
