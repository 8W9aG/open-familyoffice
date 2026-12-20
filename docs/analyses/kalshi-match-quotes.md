# Kalshi's prices on football matches against the bookmakers' average (#3719)

The maintainer asked whether the project can test sports betting strategies on Kalshi. This page measures the history of Kalshi's match markets. It then shows what the odds-dispersion rule could buy there.

## Method

Kalshi lists one event for each match, with a contract on the home team, the away team and the tie. `scripts/kalshi_matches_pull.py` ran on 2026-12-19. It joined each settled event of the twelve divisions of `football-divisions` to its football-data row, by team and date. It then read the hourly candles of each contract, which give the best bid and ask of each hour. The kick-off comes from football-data, because a market's close time depends on when the match ends.

Two times matter:

- **The decision** is 17:00 in London on the day that football-data takes the bookmakers' odds. That is the Friday for a match from Friday to Monday, and the Tuesday for the others. It is an hour before kick-off when that is earlier.
- **Kick-off** is the last candle that ended by the start of the match.

`scripts/kalshi_matches_study.py` makes the table. *Offered* counts the matches with an ask on all three contracts at the decision. *Spread* is the median of a contract, in cents. *Traded* is the median number of contracts traded on a match by then. *Cost* is the median price of all three contracts with the taker fee, in dollars, for a payout of one dollar. *Gap* is the mean absolute difference between Kalshi's mid price and the bookmakers' average without its margin, in points of probability, at the decision.

## Result

| division | first match | matches | offered | spread, decision | spread, kick-off | traded, decision | traded, kick-off | cost | gap |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Premier League (E0) | 2025-05-11 | 536 | 533 | 1 | 1 | 39,350 | 415,000 | 1.065 | 0.95 |
| Championship (E1) | 2025-10-31 | 661 | 653 | 1 | 1 | 787 | 10,211 | 1.066 | 1.18 |
| League One (E2) | 2026-04-15 | 267 | 264 | 1.5 | 1 | 50 | 1,775 | 1.066 | 1.20 |
| League Two (E3) | 2026-11-14 | 62 | 62 | 2 | 1 | 0 | 586 | 1.067 | 1.07 |
| Bundesliga (D1) | 2025-08-22 | 423 | 423 | 1 | 1 | 1,877 | 29,480 | 1.063 | 0.96 |
| 2. Bundesliga (D2) | 2026-02-13 | 252 | 252 | 2 | 1 | 33 | 2,721 | 1.075 | 0.99 |
| Serie A (I1) | 2025-08-23 | 529 | 527 | 1 | 1 | 2,115 | 66,626 | 1.065 | 0.95 |
| Serie B (I2) | 2026-02-11 | 313 | 309 | 2 | 1 | 10 | 1,509 | 1.075 | 1.37 |
| La Liga (SP1) | 2025-05-11 | 541 | 529 | 1 | 1 | 6,776 | 124,243 | 1.064 | 0.99 |
| La Liga 2 (SP2) | 2026-02-13 | 386 | 385 | 3 | 1 | 16 | 4,118 | 1.077 | 1.22 |
| Ligue 2 (F2) | 2026-08-14 | 126 | 126 | 1 | 1 | 200 | 1,876 | 1.067 | 1.32 |
| Super League Greece (G1) | 2026-01-24 | 216 | 215 | 4 | 1 | 6 | 2,279 | 1.086 | 1.48 |

The lines are in `kalshi-match-quotes.jsonl`. The rule's bets are in its last line.

## What it shows

- **There is a history, and it is short.** The first matches are from May 2025, and seven divisions start in 2026. 4,312 matches joined.
- **Kalshi agrees with the bookmakers.** Its mid price is about 1 point of probability from their average in each division, and at most 1.5. So a contract that is 5 points too cheap is rare.
- **All three outcomes cost a little less on Kalshi than at the average bookmaker.** The median match costs USD 1.066 at Kalshi's asks with the fee, and USD 1.068 at the average odds, for a payout of one dollar.
- **Two days before a match, only the top leagues trade.** By the decision, the median Premier League match had traded 39,350 contracts. The median match had traded under 60 in League One, League Two, 2. Bundesliga, Serie B, La Liga 2 and Greece. Most of the trade comes after the decision.
- **The dispersion rule finds almost nothing to buy.** It placed 24 bets in 4,278 matches, at -31.7% per unit staked, with a standard error of 24.6%. [Its write-up](../../registry/strategies/football-odds-dispersion-kalshi.md) has the result.

## Limits

- The candles don't give the size on offer, so an ask in this table may be for a few contracts.
- The bookmakers' average has no minute. Part of each gap is the time between the two prices.
- Play-offs are not in football-data's files, so their events are refused. So are 41 events that Kalshi settled at a fair price.
- The AFL has 218 settled matches, from 5 March to 26 September 2026, with a median of about 18,600 contracts traded on a match. Its quotes are not measured here.
