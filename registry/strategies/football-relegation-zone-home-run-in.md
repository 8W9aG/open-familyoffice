# Back the home team in the relegation places in the run-in

Draw `draw-1217191120`: an explore draw for a quarterly strategy in the sports betting market. The draw suggested P1, I1, F2, SP2 and I2, the divisions that the fewest strategies use. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The quarterly horizon is the rule's clock: the rule acts only in the last quarter of each season.

## In brief

- **Claim:** In the run-in, a home team in the relegation places that can still escape wins more often than its odds say.
- **Rule:** In the last quarter of the season, bet one unit at the best price on that home team when its opponent is not in the places, in five divisions.
- **Result:** Sharpe -0.04 and +0.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 37.1%; rejected.

## The claim

In the last quarter of the season, a team that is in the relegation places, and can still escape them, wins at home more often than its odds say. Back it to win, one unit, at the best pre-match price, when its opponent is not in the relegation places too. The return per unit staked is above 0.

## The mechanism

A team in the relegation places in the run-in plays each home match for its place in the division. Its players, its manager and its crowd have more at stake than in the rest of the season. Goddard and Asimakopoulos (2004) found that a match's significance for each team's final position adds to a forecast of its result, in English data. The odds are set mostly from the team's form over the season, which was bad, since the team is low in the table. So the price may leave out the extra effort. The people who lose to the rule are the bettors who back the visitor or the draw from the season's form.

The case against it is strong. A team in the relegation places is usually weak, so the rule often backs an outsider. Outsiders lose more per unit staked than favourites (the favourite–longshot bias). The market also knows the table. `football-match-significance` backed the team for which a match decided something in England, and it lost 1.6% a year. `football-relegation-sensitive-games-second-divisions` backed the team in danger on the last day only, in SP2 and I2, and made +10.0% per unit over 40 bets, but that is too few bets to measure.

## The sources

- Goddard, J. and Asimakopoulos, I. (2004), "Forecasting football results and the efficiency of fixed-odds betting", Journal of Forecasting 23(1), 51 to 67. Their match significance variable is the motive here. This unit's rule is its own, and it uses no date from the paper, since no page in `docs/literature/` gives the paper's sample end. Issue #1601 asks for its review.
- Elaad, Kantor and Krumer (2018), through `football-relegation-sensitive-games-second-divisions`, for the last day in SP2 and I2. Issue #1499 asks for its review.
- `football-doomed-team-fade`: the doomed-team test, which this unit reuses to leave out a team that can no longer escape.

There is no `source` in the spec: the rule doesn't follow a source's rule, so there is no sample end to split at.

## What the dependency graph says

Nothing. `docs/tickers/I1.md` says that `registry/graphs/all.json` has no edge into or out of I1, because the graph reads daily series and a match table is not one. The same holds for P1, F2, SP2 and I2. The thesis uses no edge.

## The exact rule

- Tickers: the Primeira Liga (P1), Serie A (I1), Ligue 2 (F2), the Segunda División (SP2) and Serie B (I2), from football-data.co.uk, on pre-match odds.
- The table: before each match date, each division's table for the season is built from the season's earlier results, with `Tables` from `football-leader-fade-run-in`. A win gets 3 points and a draw 1. The order is points, then goal difference, then goals scored. Point deductions are not in the data, so they are not applied. A season has `2 × (teams − 1)` rounds.
- In the relegation places: the team is in the bottom `R` places of that order, where `R` is the parameter `<division>_relegated`. A team level with the team just above the places on all three counts as in them.
- The run-in: the team has played at least 75% of the season's rounds (`run_in: 0.75`).
- Can still escape: the team is not doomed, by `football-doomed-team-fade`'s test with the same `R`.
- The bet: when the home team is in the relegation places, in its run-in and not doomed, and the away team is not in the relegation places, bet one unit, 1% of the bankroll, on the home team to win. The price is the best among the individual bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair exchange). Away teams and draws are not bet.
- `R` for each division: P1 2, I1 3, F2 3, SP2 4, I2 4. I2's 4 counts the play-out places, as in `football-relegation-sensitive-games-second-divisions`. One value is used in every season, so it is wrong in some: I1 relegated 4 to 2002/03, P1 3 in some seasons, and F2 2 from 2024/25.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `run_in: 0.75`, `P1_relegated: 2`, `I1_relegated: 3`, `F2_relegated: 3`, `SP2_relegated: 4`, `I2_relegated: 4`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, with a closing line value above 0, from about 1,000 bets over the five divisions and 25 seasons.

The claim is refuted if the return per unit staked is at or below the return of random bets at the best price, or the deflated Sharpe ratio is below the harness's level. A return above that of random bets but below 0 would mean that the home team in danger beats other outsiders but not the bookmakers' margin.

## The result

Rejected. Run on 2000-08-12 to 2026-05-31, 5,109 match dates, with 1,373 bets. This is the first trial of the unit, which has no family.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.8% | Random bets at the same prices: -9.8% (p = 0.014); the favourite: -5.3% |
| Mean closing line value | -1.4% | 752 bets have closing odds; 40.7% of them beat the closing line |
| Log score / Brier score | 1.0075 / 0.6034 | Closing odds: 1.0026 / 0.6004 |
| Bankroll Sharpe ratio | -0.04 | +0.9% a year, against bills' +1.9% |
| Max drawdown | -37.1% | The cap: 50% |
| Deflated Sharpe ratio | 0.416 over 1 trial | The level: 0.95 |

The checks that failed: the deflated Sharpe ratio, StepM, the excess after costs and tax, the pool candidate, the log and Brier scores against the closing odds, and the closing line value. The checks that passed: the look-ahead oracle, the drawdown, the position check and the betting benchmarks.

So the thesis did not hold. The thesis said that a return above that of random bets but below 0 would mean that the home team in danger beats other outsiders but not the bookmakers' margin, and that is the result: it beat random bets at the same prices by 9 points per unit. Its closing line value was below 0: the odds were longer at the close than at the bet, so the market did not move toward the home team before kick-off.

A diagnostic outside the harness replayed the same 1,373 bets, with the same rule and the same prices. "Implied" is the mean odds across the individual bookmakers, scaled to sum to 1. These splits were made after the test, so they are not evidence.

| Bets | Number | Home team won | Implied | Return per unit |
| --- | --- | --- | --- | --- |
| All | 1,373 | 36.6% | 35.3% | -0.8% (s.e. 4.0%) |
| Primeira Liga (P1) | 168 | 32.1% | 32.5% | -12.0% (s.e. 11.1%) |
| Serie A (I1) | 229 | 31.0% | 30.2% | +4.9% (s.e. 12.7%) |
| Ligue 2 (F2) | 263 | 37.6% | 37.4% | -1.6% (s.e. 8.4%) |
| Segunda División (SP2) | 375 | 42.7% | 38.0% | +6.5% (s.e. 6.7%) |
| Serie B (I2) | 338 | 34.9% | 35.4% | -6.6% (s.e. 7.4%) |
| 2000 to 2012 | 621 | 37.5% | 37.2% | -5.6% (s.e. 5.4%) |
| 2013 to 2026 | 752 | 35.8% | 33.7% | +3.2% (s.e. 5.7%) |

The home team won 1.3 points more often than its price said, over all bets, which is less than one standard error. Only the Segunda División shows a gap of more than a few points, and its return is within one standard error of 0. The other four divisions priced the home team in danger close to its record.

## What the unit had to do without

- **Point deductions.** football-data has none, so a club that lost points sits higher in the table here than it did in fact. The `wanted` entry asks for each league's official deductions.
- **The number of relegation places in each season.** One value is used for each division in every season. It is wrong for I1 to 2002/03 (4 places), for some P1 seasons (3 places), and for F2 from 2024/25 (2 places and a play-off).
- **Tie-breaks.** The rule orders level teams by goal difference and goals scored, but the leagues of Italy and Spain use head-to-head results first. A team level on points with the team just above the places can be put on the wrong side.

## Literature

No new literature issue. The two sources are already in open issues: Goddard and Asimakopoulos (2004) in #1601, and Elaad, Kantor and Krumer (2018) in #1499.
