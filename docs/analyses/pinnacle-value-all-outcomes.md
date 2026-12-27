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
