# Buy a Kalshi match contract when it costs less than the bookmakers' consensus

Issue #3719: the maintainer asked whether sports betting strategies can be tested on Kalshi. This thesis was written before any test. It is a new trial in the family `football-odds-dispersion`.

## In brief

- **Claim:** A Kalshi match contract that costs 5 points less than the bookmakers' consensus returns more than its cost.
- **Rule:** In twelve divisions, buy one unit of each such contract at the ask with the fee, when football-data takes the bookmakers' odds.
- **Result:** 24 bets at -31.7% per unit staked; Sharpe -1.08 and -1.0% a year against bills' +4.0%, from 2025 to 2026, with a drawdown of 9%; rejected.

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

## The result

Rejected. Run once with `scripts/backtest.py` on 2025-05-16 to 2026-12-16, 369 match dates in the twelve divisions. By the test fixed above, the claim is neither shown nor refuted: the return is below 0 by 1.3 standard errors. What the run does show is that such contracts are very rare.

| Measure | Value | Reference |
| --- | --- | --- |
| Matches with a consensus and three offers | 4,278 | 4,312 joined |
| Bets | 24 | 856 for the named-bookmaker rule, over 21 seasons |
| Return per unit staked | -31.7% (standard error 24.6%) | At Kalshi's prices too: price-matched random bets, -9.2%; the favourite, -3.9% |
| Bets won | 7 | 9.7 expected by the consensus without its margin |
| Mean closing line value | -2.5% | 37.5% of the bets beat the closing line |
| Bankroll return a year | -1.0% | Bills: +4.0% |
| Sharpe ratio | -1.08 | — |
| Maximum drawdown | 9.4% | — |
| Deflated Sharpe ratio | 0.001 over 4 trials | Level: 0.95 |
| Mean gross exposure | 0.1% | In the market on 5.1% of the dates |
| Costs | 1.4% of the starting capital | — |

- The checks that pass are the look-ahead oracle, the drawdown and the position. The checks that fail are the deflated Sharpe ratio, StepM, the excess over cash, the pool candidate check, both scores against the closing odds, the closing line value and the betting benchmarks.
- **Why there are so few bets.** At the decision, Kalshi's mid price is about 1 point from the bookmakers' average in each division (`docs/analyses/kalshi-match-quotes.md`). A gap of 5 points after the fee is far outside that.
- **Where the bets are.** 21 of the 24 are outside the Premier League, the Bundesliga, Serie A and La Liga. There, a contract has hardly traded two days before the match. Only 5 of the 24 contracts had traded as many contracts by the decision as the stake buys. Those 5 returned +26.8% and the other 19 returned -47.1%, but these groups are too small to compare.
- **What the closing line says.** The bets were at worse prices than the closing odds, on average. The named-bookmaker rule's were 10.0% better. So here the price was nearer to right than the consensus, which is the argument against the thesis. 24 bets can't settle it.
- **The family.** With four trials, `football-odds-dispersion-named-books` has a deflated Sharpe ratio of 0.989, and it stays "paper trade". The other two stay rejected.

A rerun with a lower alpha would be a search on the same 19 months, so none was made. A longer history would change the result. At this rate, 100 bets take more than six years.

## What it did without

- The size on offer at each ask. Since #3725, the paper trade of `football-odds-dispersion-named-books` records it for each match that it decides on.
- The minute of football-data's average.

## Literature issues

None opened. `docs/literature/beating-the-bookies.md` reviews the source.
