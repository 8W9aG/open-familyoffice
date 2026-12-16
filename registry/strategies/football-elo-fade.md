# Back the side that the odds favour where a goal-based Elo rating disagrees with them

Draw `draw-1216202024`: a revise draw of `football-elo-disagreement`, for a daily strategy in the sports betting market. This is the third trial of the family, after `football-elo-disagreement` and `football-elo-in-season`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates, which is the daily horizon.

## In brief

- **Claim:** Where a goal-based Elo rating and the odds disagree by 0.10, the side that the odds favour is worth backing at the best price.
- **Rule:** Bet one unit at the best pre-match price on the side that the odds rate above Elo, in D1, D2, SP1, SP2, F2 and G1.
- **Result:** Sharpe -0.05 and -7.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 95%; rejected.

## The claim

Where a goal-based Elo rating and the bookmakers' odds disagree by 0.10 or more in the home team's expected score, the odds are right more often than the rating. Then the side that the odds rate higher than Elo does is too short at the mean price, but not at the best price. So back that side, one unit, at the best pre-match price among the individual bookmakers. On the Bundesliga and the 2. Bundesliga (D1, D2), La Liga and the Segunda División (SP1, SP2), Ligue 2 (F2) and the Greek Super League (G1), the return per unit staked is above 0.

## What failed before, and how this revision addresses it

Both earlier trials backed the side that Elo favoured, and both lost:

- `football-elo-disagreement`: 12,748 bets, -4.1% per unit staked, and a mean closing line value of -1.9%. Only 38.5% of the bets beat the closing line.
- `football-elo-in-season`: it bet only after ten rounds of the season, so that the rating had read the new squad. It made 9,200 bets, -3.6% per unit staked, and -1.8% of closing line value.

The write-ups conclude that where the rating and the odds disagree, the odds are more often right, and that the price moved away from the rating before kick-off. A filter on the round of the season didn't change that. So the gap between the rating and the odds is not a sign of the odds' error. It is a sign of news that the odds hold and the rating doesn't: injuries, suspensions, line-ups, a new coach. This revision takes the other side of the same gap. It keeps the ratings, the pools, the threshold, the burn-in and the books of the first trial unchanged, so that the only change is the side that is bet.

## The mechanism

The closing line value of the first trial says that, between the time of the pre-closing odds and kick-off, the price of the Elo side lengthened by about 1.9% on average. So the price of the other side, the side the odds favour, shortened. Money that arrives late, with the team news, moves the price further in the direction of the odds, not back toward the record. A bet on the odds' side at the pre-closing price takes that move.

The ones who lose to the rule are the bettors who back a team on its record and its results, against the team news. That is the same money that the first trial copied.

Two things work against the rule. First, the margin: the bookmakers' overround is about 5% to 10% at the mean price in these divisions. The best price among the books takes back part of it, but not all of it. A closing line move of about 2% must beat what remains. Second, the side that the odds favour is often the favourite, and the favourite–longshot bias makes a favourite lose less than a longshot. So part of any result can be that bias, not the gap. The write-up compares the result with the favourite at the average price, which the harness reports, to separate the two.

## The sources

- Hvattum, L. M. and Arntzen, H. (2010), "Using ELO ratings for match result prediction in association football", International Journal of Forecasting 26(3), 460 to 470, doi:10.1016/j.ijforecast.2009.10.002. It compares the forecasts of Elo ratings with the bookmakers' odds, and finds the odds the better forecast. This repo has not read the paper itself: it is behind Elsevier's paywall, and #1778 asks for it. Its published year, 2010, is from its listing on IDEAS/RePEc. Its sample end is not known here, so the spec gives none, as in the family's earlier trials.
- Angelini, G. and De Angelis, L. (2019), "Efficiency of online football betting markets", International Journal of Forecasting 35(2), 712 to 721 (`docs/literature/football-betting-efficiency.md`). With the best odds across 41 bookmakers, from August 2006 to February 2017, the paper finds a favourite–longshot bias large enough to profit from in Spain and Greece, two of this unit's countries. No mean return there is significant. It supports the second force above: part of any profit from the odds' side can come from the bias toward favourites at the best price.
- `football-elo-disagreement` and `football-elo-in-season`: the two earlier trials of the family, whose losses on the closing line are the reason for this revision.

### The dependency graph

`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of any football division (D1's report and SP1's report, section 4). The graph reads daily series, and a match table is not one. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: D1, D2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All six are bet.
- Ratings, pools, entry ratings, home advantage and the update after each match: those of `football-elo-disagreement`, unchanged. `k = k0 (1 + |goal difference|)`, `k0: 10`.
- Expected home score from Elo: `E`. Market expected home score: `E_m = p_home + 0.5 p_draw`, with the probabilities from the mean odds across the individual bookmakers, scaled to sum to 1.
- Bet: if `E - E_m >= threshold`, one unit on the away team; if `E_m - E >= threshold`, one unit on the home team; `threshold: 0.10`. That is, the side that the odds rate higher than Elo does. The draw is never bet.
- Burn-in: a match is bet only when each team has at least `min_matches: 20` rated matches in its pool.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities.
- Benchmark: cash.
- Parameters: `k0: 10`, `threshold: 0.10`, `min_matches: 20`, `unit_stake: 0.01`, the first trial's values. No other value is run.

## The result expected, and what refutes it

Expected: a mean closing line value above 0, as the mirror of the first trial's -1.9%, and a return per unit staked near 0. The margin left at the best price is about the size of the closing line move, so the sign of the return is not clear before the test.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio, over the family's three trials, is below the harness's level. It is weakened, but not refuted, if the closing line value is above 0 but the return is not: then the odds' side does take the late move, but the margin takes more.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,053 match dates, with 12,748 bets: the same matches as `football-elo-disagreement`, on the other side.

| Measure | This unit | `football-elo-disagreement` | Reference |
| --- | --- | --- | --- |
| Return per unit staked | -0.4% | -4.1% | Price-matched random bets: -9.2%; the favourite at the average price: -5.7% |
| Mean closing line value | -3.0% | -1.9% | 38.2% and 38.5% of the bets with a closing price beat it |
| Bankroll Sharpe ratio | -0.05 | -0.78 | -7.7% a year, against bills' +1.9% a year |
| Max drawdown | -94.7% | -99.8% | — |
| Deflated Sharpe ratio | 0.03 | 0.00 | Level 0.95, over the family's 3 trials |
| Mean gross exposure | 2.5% | 2.5% | — |

The claim is refuted: the return per unit staked, -0.4%, is not above 0, and the deflated Sharpe ratio is far below its level. The bankroll still fell by 95% at its worst, as 12,748 bets of 1% each at a small loss per bet compound, with a long run of losses on the way.

The result is not the mirror that the thesis expected. Of the two sides of the same gap, the odds' side lost much less: -0.4% against -4.1% per unit staked. That agrees with the family's finding that, where the two disagree, the odds are the better forecast. But the closing line value of this side is also below 0, at -3.0%, and worse than the Elo side's -1.9%. So the closing line value of the earlier trials did not mean that the price moved toward the odds' side before kick-off. Both sides of a bet lose on the closing line by this measure, so it holds a part common to every bet: the best pre-closing price against the closing price. The thesis's mechanism, a late move that this rule takes, is not supported. The weak form also fails: the closing line value is not above 0.

What is left is the price. The bets lost 0.4% a unit, where price-matched random bets lost 9.2% (p = 0.001) and the favourite at the average price lost 5.7%. The best price among the books took back most of the margin, which was 7.6% on average. That is the favourite–longshot bias and the best price, which `football-favourites-best-price` and Angelini and De Angelis (2019) describe, more than any information in the gap.

**After the source.** The spec gives only the published year, so the harness splits at 2010-12-31. The Sharpe ratio per match date is -0.24 before and +0.13 after, against the benchmark's +3.40. The rule did not earn its benchmark after the source either, though it lost less than before.

**The family.** The reruns of `football-elo-disagreement` and `football-elo-in-season` with 3 trials in the family keep their verdicts, rejected.

**What the unit did without.**

- The paper itself, as for the revised unit (#1778). The Elo constants are the revised unit's own, unchanged.
- Team news. The gap between the rating and the odds is a proxy for news that the rating can't see. Point-in-time line-ups and injuries, under `wanted` in the revised unit's spec, would test that directly. This unit adds no new `wanted` entry.
- A closing price at each book. The closing line value compares the best pre-closing price with the closing odds, so it can't separate a move of the price from the gap between the best price and the closing price.

**Literature issues opened:** none. Hvattum and Arntzen (2010) is #1778, and Angelini and De Angelis (2019) has its page in `docs/literature/`.
