# Fade the team on a winning streak

Draw: `draw-1212193017` (explore, sports betting, daily). The draw suggested the divisions that no strategy uses much yet: P1, F2, D1, D2 and SP2. This thesis was written before any test.

This unit is the other half of the test that `football-losing-streak` started. That unit backed a team that lost each of its last four league matches, after Camerer (1989), and it was rejected. Camerer's finding has two sides: the market priced teams on a losing streak slightly too low, and teams on a winning streak slightly too high. This unit bets the second side. It reads the same streak with the opposite sign, from the same source, so it is a new trial in the family of `football-losing-streak` (`family: football-losing-streak`), not a separate idea. The family's deflated Sharpe ratio counts both trials.

## The claim

A team that won each of its last four league matches is too short in its next match, so its opponent is too long. In a match where exactly one team won each of its last `min_wins: 4` league matches of the season, back the other team to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (P1, F2, D1, D2 and SP2), the return per unit staked is above 0.

## The mechanism

People expect a run to go on (the hot-hand belief). A winning streak is in plain view in the table and the press, and casual bettors back the team in form. A bookmaker who balances its book, or who shades prices toward what its customers want, then makes the team on the streak too short. Four wins are partly luck, and luck does not persist, so the team's next result reverts toward its true strength. The bettors who lose to the rule are the ones who back the streak to go on.

The counter-claim is strong. `football-losing-streak` lost 6.3% a unit, which says that the market did not underrate a run of defeats in E0, E2, E3, F2 and D2. `football-heavy-win-fade`, which backed the opponent of a team that won its previous match by three goals or more, lost 13.7% a year and was rejected. The opponent of a team on a winning streak is often the underdog, and the favourite-longshot bias makes long prices lose more per unit staked. A streak can also be real news: a new manager, a signing or a fit squad.

## The sources

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the point-spread market priced winning streaks slightly too high and losing streaks slightly too low, though not by enough to beat the bookmaker's margin. The paper is about basketball, not football, and this unit does not have the paper's own text, so the spec gives no `sample_end` or `published` date for it. Its literature issue is #2573, which is open.
- `football-losing-streak` and `football-heavy-win-fade`: the nearest rules in this registry, and both rejected.
- `docs/literature/favourite-longshot-bias.md`: why bets on long prices lose more per unit.

The rule is this unit's own. No source gives its parameters, so the spec has no `source`.

## What the dependency graph says

The dependency graph has no edge between football divisions or from any series to a match result. D1's report (`docs/tickers/D1.md`, section 4) describes calibration at Pinnacle's close, not a predictive edge from form. P1, F2, D2 and SP2 have no report. The thesis uses no edge.

## The exact rule

- Tickers: P1, F2, D1, D2 and SP2 from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Winning streak: the team won each of its last `min_wins: 4` such matches. A draw or a loss ends the streak. A team with fewer than four matches in the season so far is not on a streak.
- Bet: when exactly one of the two teams is on a winning streak, bet one unit on the other team to win. When both or neither are, no bet. The draw and the team on the streak are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_wins: 4`, `unit_stake: 0.01`. Four is the length that `football-losing-streak` used, so it is not chosen on these data. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return per unit below the random-bet return would say that the market prices a winning streak correctly or too generously, and that the longshot side the rule backs pays the favourite-longshot bias.
