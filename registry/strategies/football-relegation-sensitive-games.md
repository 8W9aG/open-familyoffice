# Back the team fighting relegation on the last day against an opponent with nothing at stake

Draw `draw-1203001952`: an explore draw for a weekly strategy in the sports betting market. The draw suggested the SP1, G1, I1, E1 and E2 tickers. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: the rule reads the league table as it stands before each round, and acts only in a team's last round of the season.

## The claim

On the last day of a league season, a team that is in danger of relegation plays an opponent for whom the result changes nothing. The team in danger gets the result it needs much more often than in its other matches against the same opponent. If the odds price only the two teams' strength and not the difference in what is at stake, the team in danger is too long. So back the team in danger to win, one unit, at the best pre-match price among individual bookmakers. Over La Liga, Serie A, the Championship and League One, the return per unit staked is above 0.

## The mechanism

Elaad, Kantor and Krumer find that in such "sensitive" matches, the team in danger (team A) gets the result it needs 61.9% of the time. Against the same opponent in the other rounds of the same season, it gets that result 27.1% of the time. The gap is larger in countries with a worse score on the Corruption Perceptions Index. They read it as a sign of favours traded between clubs. Part of the gap may also be effort: team A plays for its place in the division, and team B has no reason to play hard. Both channels make team A stronger than its season form suggests. The people who lose to the rule are the bettors who back team B or the draw at prices set from form.

Bookmakers know the table, so they may already price the motive. That is the test: the paper does not use betting odds, so it does not say whether the market prices the effect.

## The sources

- Elaad, G., Kantor, J. and Krumer, A. (2018), "Corruption and Sensitive Soccer Games: Cross-Country Evidence", Journal of Law, Economics, and Organization 34(3), 364 to 394. The publication is given as 2018, the year of the issue. The working-paper version read here is "Corruption and Contests: Cross-Country Evidence from Sensitive Soccer Matches", University of St. Gallen Discussion Paper 2017-08, June 2017. Its data are "827 soccer matches from 75 different countries during the period 2001-2013", taken from rsssf.com. The sample end is given as 2013, so the split is at 2013. The paper does not use betting odds.
  - Its definition: "We considered a match sensitive if its result was critical to one team in immediate danger of relegation to a lower division, while the other team was relatively indifferent regarding the result. The importance of the result was defined according to the position of the team before the last day of the season." Team B is the team for which "the result of the match cannot determine whether Team B will be the champion, neither Team B will be relegated".
  - For most European countries, the paper uses the second division, because in the first division the last day often decides European places for both teams. Its Table 1 lists Italy (27 matches, 77.8% desired result), Spain (18 matches, 83.3%) and Greece (5 matches, 80.0%).
- `football-midweek-away`, `football-favourites-best-price` and `football-cod-overreaction`: the same best-price rule for the bet. They lost per unit staked; random bets lose about 6.7%.

## The exact rule

- Tickers: SP1 (La Liga), I1 (Serie A), E1 (the Championship) and E2 (League One) from football-data.co.uk, on pre-closing odds. G1 is left out. Since 2019/20, the Greek Super League has 14 teams and ends with play-off and play-out groups, so the table of the double round robin does not decide relegation on its last day. The Greek league also often deducts points.
- The table: before each match date, the rule builds each division's table for the current season from the season's earlier results in the match history. A win gets 3 points and a draw 1 point. Point deductions are not in the data, so they are not applied. The number of teams `n` is the number of teams seen in the season. Each team plays `2(n − 1)` matches. A team's matches left are `2(n − 1)` less the matches it has played. Its lowest final total is its points, and its highest is its points plus 3 for each match left.
- Team A, in danger: the match is team A's last of the season (one match left). Team A can still be relegated: at least `n − R` other teams can finish level with or above its lowest total. Team A can still stay up: fewer than `n − R` other teams finish above its highest total for certain. `R` is the number of teams relegated. A level total counts as possible both ways, because the rule does not apply the tie-breaks.
- Team B, with nothing at stake: team B can't be relegated, because fewer than `n − R` other teams can reach its lowest total. And team B can't reach the top places, because at least `top` other teams finish above its highest total for certain. `top` is 6 in E1 and E2 (the promotion play-offs), and 7 in SP1 and I1 (the European places).
- Relegated teams `R`: 3 in E1, SP1 and I1, and 4 in E2. Serie A had 18 teams to 2003/04 and relegated 4, so `R` is 4 for I1 when it has 18 teams.
- Bet: one unit, 1% of the bankroll, on team A to win, at the best price among the individual bookmakers in the file (not the `Avg` or `Max` summaries and not the Betfair exchange). The draw is not bet, even when a draw would be enough for team A.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `rounds_left: 1`, `E1_relegated: 3`, `E2_relegated: 4`, `SP1_relegated: 3`, `I1_relegated: 3`, `I1_18_relegated: 4`, `E1_top: 6`, `E2_top: 6`, `SP1_top: 7`, `I1_top: 7`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0 on team A's win, both before and after 2013. The paper's effect is larger where corruption is perceived to be higher, so it should be stronger in Serie A and La Liga than in England.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2013 but not after it. The sample is small: about one to three sensitive matches in each division and season. So a refutation may only show that the effect is too small to measure here, not that it is absent.
