# Back any outcome at a price above Pinnacle's fair odds

## The claim

Pinnacle's price without its margin is a fair one. A bookmaker that pays more offers value, whatever the outcome is. The parent [`football-favourites-pinnacle-value-kelly`](football-favourites-pinnacle-value-kelly.md) backs only favourites. The same edge should exist on draws and on the weaker team.

## The mechanism

Pinnacle has a small margin and takes large bets from winners, so its price holds what they know. Other bookmakers change their prices later. The bettor who takes such a price is paid by the slower bookmaker. A bookmaker that finds a winner can limit the account, and that is the reason why the edge can last.

## The sources

- The idea is Joseph Buchdahl's, from 2015. No page of his that states a last day of data was read, so the spec names no source.
- The dependency graph is not used. It has no football series.

## The rule

- **Matches:** the 22 divisions in the basket [`football-all-divisions`](../baskets/football-all-divisions.yaml).
- **Fair probability:** Pinnacle's pre-closing home, draw and away odds, scaled to sum to 1.
- **Bet:** each outcome whose best price among the other named bookmakers is above its fair odds.
- **Stake:** the parent's, half the Kelly stake and at most 5% of the bankroll.
- **End:** no bet from 23 July 2025, when Pinnacle's prices in the files became out of date.

## What is expected, and what would refute it

This part was committed before the harness ran the rule.

- **Expected:** a monthly Sharpe ratio of about +1.1 since 2016. The study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487) gives that figure in its own model.
- **Refuted:** when the return per unit staked since 2016 is not above 0 by two standard errors.
- **The years are not new.** The study chose this rule after it read the parent's record, and it is the seventh trial of the family. So a pass here confirms the arithmetic. It is not fresh evidence for the idea.
