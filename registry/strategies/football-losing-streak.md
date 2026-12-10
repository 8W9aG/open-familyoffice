# Back the team on a losing streak

Draw: `draw-1210162021` (explore, sports betting, daily).

## The claim

A team that lost each of its last four league matches is too long in its next match. Bettors read a run of defeats as a crisis and back against the team, and the bookmakers shade their prices toward that view. But four results are mostly noise: much of a run of losses comes from bad luck, which does not persist. So in a match where one team lost each of its last `min_losses: 4` league matches of the season and its opponent did not, back that team to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (E0, E2, E3, F2 and D2), the return per unit staked is above 0.

## The mechanism

People expect a run to go on (the hot-hand belief). Camerer (1989) found that the basketball point-spread market priced teams on a winning streak slightly too high and teams on a losing streak slightly too low, though not by enough to beat the bookmaker's margin. A losing streak is the most visible kind of football form: the table, the press and the manager's position all repeat it. The bettors who lose to the rule are the ones who back the streak to go on.

The counter-claim is strong. In this registry, `football-cod-overreaction` and its family, which back teams after five results below their odds, found no edge. `football-heavy-defeat-rebound`, which backs a team after one heavy defeat, was rejected. A team that loses four in a row is often simply weak, so the rule mostly backs long prices, and the favourite-longshot bias makes long prices lose more per unit staked. A streak can also be real news: injuries, a sale of players, or a manager about to be sacked.

## The sources

No paper or post found by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`.

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the betting market's response to winning and losing streaks.
- Wheatcroft, E. (2020). "Profiting from overreaction in soccer betting odds." *Journal of Quantitative Analysis in Sports* 16(3), 193–209. Overreaction to a run of results below the odds. Its literature issue is #1467.
- `football-cod-overreaction` and `football-heavy-defeat-rebound`: the nearest rules in this registry.

## What the dependency graph says

The dependency graph and the ticker reports in `docs/tickers/` have no page for the football divisions, so the graph gives no edge between them. The thesis uses no edge.

## The exact rule

- Tickers: E0, E2, E3, F2 and D2 from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Losing streak: the team lost each of its last `min_losses: 4` such matches. A team with fewer than four matches in the season so far is not on a streak.
- Bet: when exactly one of the two teams is on a losing streak, bet one unit on that team to win. When both or neither are, no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_losses: 4`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A loss similar to `football-heavy-defeat-rebound`'s would say that the market prices a run of defeats correctly, or too generously, in these divisions.
