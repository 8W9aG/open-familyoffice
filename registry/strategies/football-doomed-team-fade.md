# Back the opponent of a team that is already relegated

Draw: `draw-1216022459` (explore, sports betting, daily).

## The claim

A team that can no longer escape the automatic relegation places plays its last league matches for nothing. Its price still comes from its season's results, so its opponent wins more often than its price says. A bet on the opponent to win at the best pre-match price earns more than the margin costs.

## The mechanism

When a team is certain to go down, its remaining league matches don't change its future. Clubs in that position often start young players, rest players whose contracts end, and plan for the lower division. Players who expect to leave have little reason to take risks. The bookmakers price the team on its form over the season. That form already is poor, but it was earned while the team still fought. The bettors who lose to the rule are those who back the relegated team at a long price, or who back the draw, on its season's record.

This unit is the mirror of `football-clinched-champion-fade`, which backed the opponent of a champion that could no longer lose the title. That unit was rejected (Sharpe +0.03). A champion that has won its title still has reasons to win, such as records, the fans and players' places in the next season's team. A relegated team has fewer: many of its players leave in the summer. So the effect, if there is one, is more likely at the bottom of the table than at the top. The rule here is a sibling of that unit, not a revision of it: the trigger is a different team in a different position. So its spec names no `family`.

`football-match-significance` and `football-relegation-sensitive-games` back the team for which the match still matters. This unit asks the opposite question: does the market price the team for which nothing is left to play?

## The sources

No paper or post read by this unit tests this rule. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search. It reads only the registry and `docs/literature/`.

- Elaad, Kantor and Krumer (2018), "Corruption and sensitive soccer games", the source of `football-relegation-sensitive-games`. They find that the incentives of a match change its result late in the season. Its literature issue is #1499.
- Goddard and Asimakopoulos (2004), the source of `football-match-significance`. They find that a match's significance for each team predicts its result beyond the odds. Its literature issue is #1601.
- `docs/literature/favourite-longshot-bias.md`: the opponent of a relegated team is most often the favourite, the cheapest side of the market.

## What the dependency graph says

The draw's divisions, P1, F2, E0, E1 and D2, have no research report in `docs/tickers/`, and the graph gives no edge from another series to a division's results. The thesis uses no edge.

## The exact rule

- Tickers: the draw's suggested divisions, P1, F2, E0, E1 and D2, from football-data.co.uk, on pre-closing odds.
- Table: each division's table for the season, built from the league matches before the match date, with 3 points a win and 1 a draw, and no point deductions (the `Tables` of `football-leader-fade-run-in`).
- Rounds: a season has `2 × (teams − 1)` rounds, where `teams` is the number of teams seen in the division's season. A team's matches left are the rounds less its matches played, never fewer than 0. Its highest total is its points plus 3 for each match it has left.
- Relegated places: the fewest automatic relegation places that the division had in any season of the files: `E0_relegated: 3`, `E1_relegated: 3`, `D2_relegated: 2`, `P1_relegated: 2` and `F2_relegated: 2`. A play-off place doesn't count. Where a season relegated more teams, the rule misses some relegated teams, but never calls a team relegated that can still stay up.
- Doomed: a team is doomed when at least `teams − relegated` other teams have more points now than the team's highest total. A tie on points doesn't count, because the rule doesn't apply the tie-breaks. No team is doomed before every team has played `teams − 1` matches, which guards against a table that doesn't yet hold every team.
- Bet: in each match of a doomed team, bet one unit on its opponent to win. When both teams are doomed, there is no bet. The draw and the doomed team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the bet of `football-heavy-defeat-rebound`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean of each outcome's inverse odds across the same bookmakers, scaled to sum to 1.
- Benchmark: cash.
- Parameters: the relegated places above and `unit_stake: 0.01`. They are facts about the divisions, set before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a mean closing line value above 0 (the market learns of the rotated team before kick-off), and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return near that of random bets at the same prices would say that the market prices a relegated team's lack of motive correctly.
