# Back the home team when the away team is on a consecutive away match

Draw: `draw-1222055153` (explore, sports betting, weekly).

## The claim

In European league football, bookmakers price a team on a second consecutive away match too short. They therefore price its home opponent too long. Suppose the away team also played away in its previous league match of the season. A bet on the home team at the best pre-match price earns more than the bookmaker margin costs.

## The mechanism

Round-robin football leagues try to alternate each club's home and away matches. When fixture constraints force a team to play two away matches in a row, scheduling researchers call it an away break. Goossens and Spieksma (2012) show that European leagues treat consecutive away matches as a handicap and work to keep them rare.

The cost of an away break is both physical and routine. The travelling squad spends two straight rounds on the road, with extra travel and less recovery at its own training ground. It also plays twice in a row without home support. If bookmakers price each match from team strength and a fixed home advantage, they may understate the extra drag of a second straight away trip. The bettors who lose to this rule price the away team from its season record alone. The bookmakers who lose do not widen the home advantage for an away break.

The counter-claim is strong. Bookmakers set prices on every league fixture, and the schedule is public weeks in advance. In this registry, `football-rest-advantage`, `football-rest-match-load`, and `football-midweek-away` tested other schedule effects and were all rejected. Their bets lost about the bookmaker margin. A second consecutive away trip may lower the away team's win rate slightly. Even so, the effect may be smaller than the 3% to 7% margin in pre-closing odds.

## The sources

No paper or post read by this unit tests a betting rule on consecutive away matches. The rule is this unit's own, so its spec has no `source` field.

- Goossens, D. and Spieksma, F. C. R. (2012). "Soccer schedules in Europe: an overview." *Journal of Scheduling* 15(5), 641–651. The mechanism: why European football schedules minimise consecutive away breaks.
- `docs/literature/football-betting-efficiency.md`: Angelini and De Angelis (2019) on the efficiency of European football betting odds.
- `football-rest-advantage` and `football-midweek-away`: the nearest schedule-based rules in this registry.

## What the dependency graph says

The ticker reports for `I1`, `D2`, and `E3` (`docs/tickers/I1.md`, `docs/tickers/D2.md`, `docs/tickers/E3.md`) state that `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of these divisions. The graph reads daily price series, and a match table is not one. `P1` has no ticker report. The thesis uses no graph edge.

## The exact rule

- Tickers: the four football divisions in the draw's suggestions: `P1` (Primeira Liga), `I1` (Serie A), `D2` (2. Bundesliga), and `E3` (English League Two), from `football-data`. The fifth suggested ticker, `AFL`, has no odds in `afl-tables`, so the rule omits it.
- Previous match: each team's most recent played league match in the same division and season before the match date, in date order.
- Away break: the away team of the fixture played away in each of its last `min_away_run: 1` played league matches in the same division and season. This means the fixture is at least its second consecutive away league match.
- Bet: when the away team is on an away break, bet one unit on the home team to win. When the away team has no prior league match in the season, or played at home in its previous league match, place no bet. Draws and away wins are never bet.
- Price: the best pre-match price among the individual bookmakers in `football-data`'s files, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll per unit (`unit_stake: 0.01`).
- Forecast for the scoring checks: the mean-odds probabilities across the same individual bookmakers, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_away_run: 1`, `unit_stake: 0.01`. I choose both before any test and run no other value.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a positive mean closing line value, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A loss near the bookmaker margin with a negative closing line value would show that the market already prices consecutive away trips.
