# Back a named bookmaker's price when it beats the consensus, in 22 divisions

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
