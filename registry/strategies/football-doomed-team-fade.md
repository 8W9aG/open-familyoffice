# Back the opponent of a team that is already relegated

Draw: `draw-1216022459` (explore, sports betting, daily).

## In brief

- **Claim:** A team that can no longer escape relegation has nothing to play for, so its opponent's price is too long.
- **Rule:** In each later league match of a team certain to go down, bet 1% on its opponent to win at the best pre-match price, in five divisions.
- **Result:** Sharpe -0.04 and +1.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 10.9%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 5,307 match dates, with 453 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.9% | Random bets at the same prices: -7.6% (p = 0.144); the favourite: -5.4% |
| Mean closing line value | -1.2% | 48.4% of the 256 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.04 | +1.6% a year, against bills' +1.9% a year |
| Max drawdown | -10.9% | — |
| Deflated Sharpe ratio | 0.420 | Level 0.95 |
| Bets' prices | 1.08 to 4.00 | Mean margin 7.4% |

The claim is refuted by its own test: the return per unit staked is below 0, at -0.9%, and the verdict is `rejected`. The bets lost less than random bets at the same prices (-7.6%) and less than all favourites (-5.4%), but the price-matched null does not reject chance (p = 0.144). With 453 bets, mostly on favourites, the standard error is about 4% a bet, so the result can't tell a small edge from none.

The closing line moved against the bets: their mean closing line value is -1.2%, and fewer than half beat the closing price. So the late money didn't find a weakened relegated team that the early prices had missed. If clubs rotate players after relegation, the market already prices it, or the effect is too small to see here. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does. The rule bets in about 5% of match dates (mean gross exposure 0.09%), so the bankroll figures are mostly the bill rate.

The result agrees with `football-clinched-champion-fade` (Sharpe +0.03, rejected), its mirror at the top of the table. In both, a team with nothing left to play for is priced about right. The two units say together that the bookmakers in these divisions price the end-of-season incentive, at the top of the table and at the bottom.

## What the unit had to do without

- Only five divisions, the draw's, and 453 bets in 26 seasons. A team is certain to go down only in the last few rounds, so each season gives few bets.
- No point deductions. A club that lost points is placed wrongly in the table, so a few relegations are found late or too early.
- The fewest automatic relegation places of each division in any season. In seasons with more places, the rule misses some relegated teams. Play-off places are not counted.
- No team sheets, so the rule can't see whether a relegated team rotated its players, which is the mechanism.
- One set of parameters, facts about the divisions set before the test. No other value was run.

## Datasets that would help

Recorded under `wanted` in the spec: each league's starting line-ups, to test the mechanism and to bet only when the relegated team rotates, and each season's point deductions and relegation places, to build the true table.

## Literature

The thesis cites Elaad, Kantor and Krumer (2018), whose literature issue is #1499, and Goddard and Asimakopoulos (2004), whose literature issue is #1601. It cites no other new source, so no new literature issue is opened.
