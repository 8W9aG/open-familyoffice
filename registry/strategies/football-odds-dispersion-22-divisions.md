# Back a named bookmaker's price when it beats the consensus, in 22 divisions

## In brief

- **Claim:** a named bookmaker's price far above the average of many bookmakers returns more than its cost, in any division.
- **Rule:** in 22 divisions, bet one unit at the best named price when it is above 1 over the consensus probability, less 0.05.
- **Result:** Sharpe +1.00 and +15.2% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 14%; rejected.

## The claim

The live rule [`football-odds-dispersion-named-books`](football-odds-dispersion-named-books.md) bets when one bookmaker pays much more than the others. The error that it bets on is a bookmaker's, and not a league's. So the same rule should also pay in divisions that it has not read.

## The mechanism

A bookmaker that sets a price far above the mean of the others is slow, or wants to attract customers. The mean of many bookmakers is a good forecast of the result. So the bettor who takes the high price is paid by the bookmaker who set it.

## The sources

- Kaunitz, Zhong and Kreiner (2017) test the rule on data to 2015.
- The dependency graph is not used. It has no football series.

## The rule

- **Matches:** the 22 divisions in the basket [`football-all-divisions`](../baskets/football-all-divisions.yaml). Ten of them are not in the live rule's basket.
- **Bet, price and stake:** the live rule's, with no change. The margin is 0.05 and the stake is 1% of the bankroll.

## What is expected, and what would refute it

This part was committed before the harness ran the rule on 22 divisions.

- **Expected:** a return per unit staked above 0 by two standard errors in the ten new divisions alone.
- **Refuted:** when the return per unit staked of all bets since 2016 is not above 0 by two standard errors.
- **The years are not new.** A study in the draft [#4487](https://github.com/8W9aG/open-familyoffice/pull/4487) ran this test in its own model first, and the rule passed there. So a pass here confirms the arithmetic. It is not fresh evidence for the idea.

## The result

The harness ran the rule once. The verdict is **rejected**: the deflated Sharpe ratio is 0.503 over the family's five trials, under the level of 0.95. The rule's forecast also scores worse than the closing odds, as the forecast of each member of the family does.

| Return per unit staked | Bets | Return | Standard error |
| --- | --- | --- | --- |
| Ten new divisions, all years | 799 | +11.8% | 4.8% |
| Ten new divisions, from 2016 | 237 | +24.3% | 8.7% |
| Twelve old divisions, all years | 856 | +22.0% | 5.1% |
| All 22 divisions, from 2016 | 468 | +22.6% | 5.9% |

**The thesis is not refuted.** The return is above 0 by two standard errors in the ten new divisions alone. The monthly Sharpe ratio over the bills is +0.86 from 2018, and +0.28 from 2023.

## What weakens it

- **Bookmakers limit winners.** The test takes each price at one unit, and a real account can be limited after a few wins.
- **The prices can be from different moments.** A best price and the average of all the prices may not be from the same minute.
- **There are few recent bets.** The ratio from 2023 is lower than that of the earlier years.
