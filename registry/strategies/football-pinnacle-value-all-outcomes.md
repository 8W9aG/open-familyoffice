# Back any outcome at a price above Pinnacle's fair odds

## In brief

- **Claim:** any outcome that pays more than Pinnacle's fair odds offers value.
- **Rule:** back it at the best price of 22 divisions' other bookmakers, staking half Kelly, at most 5% of the bankroll.
- **Result:** Sharpe +0.94 and +44.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 62.2%; rejected.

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

## The result

The harness ran the rule once. The verdict is **rejected**: the deflated Sharpe ratio is 0.857 over the family's eight trials, under the level of 0.95. The drawdown of 62.2% is over the cap of 50%. The fair odds also score worse than the closing odds.

| Return per unit staked | Bets | Return | Standard error |
| --- | --- | --- | --- |
| Ten new divisions, from 2016 | 10,020 | +5.6% | 2.4% |
| Twelve old divisions, from 2016 | 29,598 | +5.2% | 1.3% |
| All 22 divisions, from 2016 | 39,618 | +5.3% | 1.1% |

The table counts every bet that the rule asks for, 64,279 since July 2005. The harness places 44,391 of them, because the stakes of one day can't be more than the bankroll. Those return +5.1%.

**The thesis is not refuted.** The return since 2016 is above 0 by more than four standard errors. The monthly Sharpe ratio over the bills is +1.02 from 2016, near the expected +1.1. It is +0.94 from 2018 and +0.87 from 2023.

## What weakens it

- **The gain against the closing price is small.** The bets beat the closing odds by 0.5% on average, and 54% of them beat it. The return per unit staked is ten times that, so a part of it can be luck, or prices that nobody could take.
- **Bookmakers limit winners.** The test places 44,391 bets, and a real account can be limited after a few wins.
- **The stake is large.** Half the Kelly stake gives the drawdown of 62.2%. A portfolio that sizes the strategy by its risk stakes less.
