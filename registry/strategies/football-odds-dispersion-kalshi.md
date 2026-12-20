# Buy a Kalshi match contract when it costs less than the bookmakers' consensus

Issue #3719: the maintainer asked whether sports betting strategies can be tested on Kalshi. This thesis was written before any test. It is a new trial in the family `football-odds-dispersion`.

## What came before

`football-odds-dispersion-named-books` has the verdict "paper trade": 856 bets at +22.0% per unit staked, from 2005 to 2026. Its write-up names two doubts. The bookmakers' prices and their average may not be from the same moment. And bookmakers limit the accounts of winners. Kalshi is an exchange: traders trade with each other, and its history gives the best ask of each hour.

## The claim

The mean of the bookmakers' odds is a good forecast of a football match. When Kalshi's contract on an outcome costs at least 5 points less than that forecast, after the fee, it returns more than its cost.

## The mechanism

Many of Kalshi's traders are not professional, and the smaller leagues trade little. So a contract can stay below its fair price for a time. The trader who sold it, or who left the offer there, loses to the rule. The argument against: market makers on Kalshi read the same bookmakers' odds, so a large gap may be rare. A gap may also mean that the bookmakers' average is the older price.

## The sources

- Kaunitz, Zhong and Kreiner (2017), "Beating the bookies with their own numbers", arXiv:1710.02824, reviewed in `docs/literature/beating-the-bookies.md`. Sample end: 2015. Published: 2017.
- The family's three earlier members, with the results in their write-ups.

## What the dependency graph says

Nothing. The graph reads daily bars, and a football division has none.

## The exact rule

- Tickers: the twelve divisions of `football-divisions`.
- Consensus: for each outcome, `pcons = 1 / Avg`, with football-data's pre-closing odds, as in the rest of the family.
- Price: Kalshi's yes ask `p`, plus the taker fee `0.07 × p × (1 − p)`.
- Time of the price: the last hourly candle that ended by 17:00 in London on the Friday (for a match from Friday to Monday) or the Tuesday (from Tuesday to Thursday). It is an hour before kick-off when that is earlier.
- Bet: one unit, 1% of the bankroll, on each outcome whose cost is below `pcons − 0.05`.
- No bet on a match that has no consensus, or no offer on one of the three contracts.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: few bets, at a return per unit staked above 0. The named-bookmaker rule placed 136 bets in its last eight seasons, and this history is 19 months. The claim is refuted if the return per unit staked is at or below 0 by more than two standard errors. With fewer than about 100 bets, the standard error is near 15 points, so the test can refute a large edge but can't confirm a small one.
