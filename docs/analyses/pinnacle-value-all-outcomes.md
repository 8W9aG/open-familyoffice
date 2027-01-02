# Bets above Pinnacle's margin-free price, on every outcome and division (2026-12-27)

The registry's `football-favourites-pinnacle-value-kelly` was rejected on its deflated Sharpe ratio. But its write-up gives a Sharpe ratio of +0.96 after 2017. It backs only favourites, in twelve divisions. The idea comes from Buchdahl's work of 2015: Pinnacle's price without its margin is the fair one, and any bookmaker that pays more offers value. That idea is not limited to favourites or to twelve divisions. This page was committed before any result of W1 was computed.

## W1, fixed before it runs

- **Matches:** all 22 divisions of football-data.co.uk, from 2012/13, when Pinnacle's prices start.
- **Fair probability:** Pinnacle's pre-closing home, draw and away odds, scaled to sum to 1.
- **Bet:** each outcome whose best pre-match price among the live rule's named bookmakers, without Pinnacle, is above its fair odds. Home, draw and away all count.
- **Stake:** the registry unit's own, half the Kelly stake from the fair probability and at most 5% of the bankroll. A day's stakes are at most 100% of the bankroll, and are scaled down above it.
- **End:** no bet from 23 July 2025, when Pinnacle's prices in the files became out of date.
- **Runs:** one. The stress takes 2% off each price's profit.
- **Out of sample:** from January 2016.
- **P9:** P8 with W1 as one more member, sized and charged as the others. The money staked each day is what W1 takes from the budget.

## What would refute it

W1 fails when its return per unit staked from 2016 is not above 0 by two standard errors. The goal fails when P9 is under 2.0 on monthly returns from 2018. This is the seventh trial of the registry's family, and W1 was chosen after reading the +0.96 above.

W1 can't trade today without another source of Pinnacle's prices. A pass would show that the rule worked, not that it can start now.

## Result of W1 and P9

Run once on 27 December 2026.

| W1 | Bets | Return per unit of money staked | Return with a flat stake | Standard error, flat |
| --- | --- | --- | --- | --- |
| All years | 44,389 | +5.1% | +0.9% | 0.9% |
| From 2016 | 29,727 | +5.1% | +0.3% | 1.1% |
| The ten divisions that the registry's unit did not use, from 2016 | 10,020 | +5.6% | +1.0% | 2.1% |

W1's monthly Sharpe ratio is +1.17 from 2016 to May 2025 (t = 3.6), so W1 passes. With 2% off each price's profit, the ratio from 2016, idle months included, falls from +1.10 to +0.83.

| Portfolio, monthly Sharpe ratio | From 2018 | t | From July 2021 | From 2023 | Excess a year | Volatility | Drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P8 | +1.87 | 5.6 | +1.62 | +1.22 | 8.2% | 4.4% | 5.7% |
| P9 | +1.99 | 6.0 | +1.74 | +1.31 | 9.6% | 4.8% | 5.4% |

**The goal is not met: +1.99 is under 2.0.** P9 is proven above 0 on each of the three spans.

- **The stake makes the result.** A flat stake earns almost nothing. The money goes to the bets with the largest edge, and those are the ones most likely to be old prices.
- **Prices above the recorded maximum earn the most:** +15.2% on 1,025 bets. The other 28,702 bets with a recorded maximum earn +3.9%.
- **W1's returns move with the live football rule's,** at a monthly correlation of +0.51.

## W2, fixed before it runs

W1 can't trade now, because it has no fair price from 23 July 2025. W2 is W1 with one more rule: from that date, the fair probability comes from the bookmakers' average odds, scaled to sum to 1. All else is W1's.

- **The gate:** first, the same average-based rule runs alone from 2016 to May 2025, where Pinnacle's prices exist for comparison. W2 is used only when that check is above 0 by two standard errors on monthly returns. Otherwise the switch has no support, and P9 stands at +1.99.
- **P10:** P8 with W2 as one more member, sized as W1 was.
- **A caution, written now:** P9 is 0.01 from the goal, and W2 changes only the last 17 months. So a P10 a little above 2.0 would be noise beside its standard error of about 0.35. It would meet the number, and not show more skill than P9.

## Result of W2: rejected

| Rule | Span | Monthly Sharpe ratio | t | Return per unit of money staked |
| --- | --- | --- | --- | --- |
| The gate: the average as the fair price | 2016 to May 2025 | +0.24 | 0.7 | +1.1% |
| W2, after the switch | from August 2025 | -3.11 | -3.7 | -24.3% |

The gate fails, so the switch has no support and W2 is not used. The portfolio with it gives +1.95. P9 stands at +1.99.

- **The edge needs Pinnacle's prices.** The bookmakers' average is not a fair price that this rule can use.
- **P9 can't run today.** One of its members has had no input since July 2025. The best portfolio whose members can all trade is P8, at +1.87.
- **Correction, 28 December 2026:** the point above is wrong. The Odds API still lists Pinnacle's prices, so W1 has an input today. `fund-risk-premiums.md` gives the portfolio that uses it.
