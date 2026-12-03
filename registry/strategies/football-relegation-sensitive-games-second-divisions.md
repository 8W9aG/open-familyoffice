# Back the team fighting relegation on the last day in Spain's and Italy's second divisions

Draw `draw-1203012154`: a revise draw for a weekly strategy in the sports betting market. It revises `football-relegation-sensitive-games`, so it is a new trial in that family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: the rule reads the league table as it stands before each round, and acts only in a team's last round of the season.

## What failed in the first trial

`football-relegation-sensitive-games` backed team A in La Liga (SP1), Serie A (I1), the Championship (E1) and League One (E2). It lost 6.0% per unit staked over 106 bets, and it was rejected. Its write-up gave two reasons to revise it:

- **The divisions.** For European countries, the paper uses the second division, because in the first division the last day often decides European places for both teams. The first trial used two first divisions and two English divisions. It did not use the paper's own divisions for Spain and Italy, the Segunda División (SP2) and Serie B (I2).
- **The split by country.** In Serie A and La Liga, team A won 61.0% of the time against 49.9% implied, for +15.7% per unit (s.e. 15.7%, 41 bets). In England it lost 19.6% per unit. That is the order of the paper's corruption index, but it was a split found after the test, so it is not evidence. It needs data that the family has not seen.

This revision answers both. It runs the same rule, with no change to its code, on SP2 and I2 only. Those divisions are the paper's own for Spain and Italy, and no trial in this family has seen their results. The first trial's SP1 and I1 bets are left out on purpose: they suggested the split, so they can't test it.

## The claim

On the last day of the season in the Segunda División and Serie B, a team that is in danger of relegation plays an opponent for whom the result changes nothing. Back the team in danger to win, one unit, at the best pre-match price among the individual bookmakers. The return per unit staked is above 0.

## The mechanism

Elaad, Kantor and Krumer find that in such "sensitive" matches, the team in danger (team A) gets the result it needs 61.9% of the time, against 27.1% against the same opponent in the other rounds of the same season. The gap is larger in countries with a worse score on the Corruption Perceptions Index, and Italy and Spain are two of the countries with the largest gap in their Table 1. They read the gap as a sign of favours traded between clubs. Part of it may also be effort: team A plays for its place in the division, and team B has no reason to play hard.

The first trial showed that in the first divisions, the market prices most of the motive. Second divisions get less attention from bettors and from the bookmakers' traders, and their prices are set with wider margins and less money. So a motive that the first-division price already holds may be left out of the second-division price. The people who lose to the rule are the bettors who back team B or the draw at prices set from form.

## The sources

- Elaad, G., Kantor, J. and Krumer, A. (2018), "Corruption and Sensitive Soccer Games: Cross-Country Evidence", Journal of Law, Economics, and Organization 34(3), 364 to 394. As in the first trial, the working paper (University of St. Gallen Discussion Paper 2017-08, June 2017) states its data as "827 soccer matches from 75 different countries during the period 2001-2013". The sample end is given as 2013 and the publication as 2018, so the split is at 2013. The paper does not use betting odds. Its Table 1 lists Italy (27 matches, 77.8% desired result) and Spain (18 matches, 83.3%), from the second divisions.
- `football-relegation-sensitive-games`: the first trial, with the rule, its table and its bet, and its result by division.

## The exact rule

The rule is the first trial's rule (`open_familyoffice/strategies/football_relegation_sensitive_games.py`). Only the divisions and their parameters change.

- Tickers: SP2 (the Segunda División) and I2 (Serie B) from football-data.co.uk, on pre-closing odds. They are registered in this PR.
- The table: before each match date, the rule builds each division's table for the current season from the season's earlier results. A win gets 3 points and a draw 1 point. Point deductions are not in the data, so they are not applied. The number of teams `n` is the number of teams seen in the season, and each team plays `2(n − 1)` matches.
- Team A, in danger: the match is team A's last of the season. Team A can still finish in the bottom `R` places, and can still finish above them. A level total counts as possible both ways, because the rule does not apply the tie-breaks.
- Team B, with nothing at stake: team B can't finish in the bottom `R` places, and at least `top` other teams finish above its highest total for certain.
- Relegated places `R`:
  - SP2: 4. The Segunda División relegates its bottom four.
  - I2: 4. Serie B relegates its bottom three or four teams at once, and the two teams above them meet in a play-out whose loser goes down. With 20 or 22 teams, that is four places in which a team can be relegated. In 2018/19, with 19 teams, it is 3 (`I2_19_relegated: 3`). A team in a play-out place can still be relegated, so it counts as in danger.
- Top places `top`: 6 in SP2 (two promoted, and the play-offs for places 3 to 6). 8 in I2 (two promoted, and the play-offs for places 3 to 8 since 2013/14; before that, places 3 to 6). The larger value is used in every I2 season, so team B is never a team that could still reach the play-offs.
- Bet: one unit, 1% of the bankroll, on team A to win, at the best price among the individual bookmakers in the file (not the `Avg` or `Max` summaries and not the Betfair exchange). The draw is not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `rounds_left: 1`, `SP2_relegated: 4`, `I2_relegated: 4`, `I2_19_relegated: 3`, `SP2_top: 6`, `I2_top: 8`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper and the first trial's Italy and Spain split: a return per unit staked above 0 on team A's win, both before and after 2013, with a closing line value above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2013 but not after it, since the paper's own Italian and Spanish matches are in the span to 2013. The sample is small: one to three sensitive matches in each division and season, so about 50 to 120 bets. The harness's position check will fail for so few bets. So a refutation may only show that the effect is too small to measure here, not that it is absent.
