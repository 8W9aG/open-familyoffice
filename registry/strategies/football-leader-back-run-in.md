# Back the league leader in the last quarter of the season

Draw `draw-1210220359`: a revise draw for a quarterly strategy in the sports betting market, on `football-leader-fade-run-in`. This thesis was written before any test. It is a new trial in the family `football-leader-fade-run-in`, and the old unit's result stays published.

## The claim

In the last quarter of the season, the team at the top of its division's table is too long, not too short. So in each match that the leader plays in the run-in, back the leader to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (F2, D2, E2, E1 and E3), the return per unit staked is above 0.

## What failed in the unit that this revises

`football-leader-fade-run-in` backed the leader's opponent in the run-in. It was rejected: it lost 12.7% per unit staked on 1,220 bets, more than the 7.7% bookmaker margin and more than price-matched random bets (-8.4%). Its mean closing line value was -4.2%, and only 34.2% of its bets beat the closing price. So the odds moved toward the leader before kick-off. The evidence was against the opponent, not against the leader, so the claim of this unit is the reverse: back the leader, at the same prices, in the same matches.

This direction was chosen after the old unit's result was known. That is hindsight, so this unit is counted as a trial in the same family, and the deflated Sharpe ratio counts both trials.

## The mechanism

- **What is at stake.** In the run-in, the leader plays for the title and promotion, which in these divisions has a large money value. Many of its opponents are mid-table and have nothing to win. The bookmaker's price may not move enough for this difference in effort.
- **The late money.** The old unit's negative closing line value says that informed money backs the leader before kick-off. The best early price is longer than the close, so a bet at that price may keep part of the move.
- **The favourite–longshot bias.** The leader is usually the favourite. Short prices lose less per unit than long ones (`docs/literature/football-betting-efficiency.md`, `docs/literature/favourite-longshot-bias.md`), so the loss from the margin is smaller than on the old unit's bets.

The ones who lose to the rule are the bettors who back the leader's opponent, as an underdog at a long price, and bookmakers whose early price is slow to follow the late money.

Two things cut against the rule. The bookmaker margin is still 5% to 8%, and backing all favourites at the best price was rejected in this registry (`football-favourites-best-price`). `football-match-significance`, which backs the team that still has something to win in English run-ins, was also rejected (Sharpe -0.13). So the bias toward the leader must be larger than the margin, which the old unit's -12.7% against -8.4% for random bets does not show by itself.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- `football-leader-fade-run-in` in this registry: the result that this unit revises.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019) and `docs/literature/favourite-longshot-bias.md`: the favourite–longshot bias.
- `football-match-significance` and `football-favourites-best-price` in this registry: a rule on the run-in and a rule on favourites, both rejected.

## What the dependency graph says

Nothing. The graph has no node for a football division (`registry/graphs/all.json` names none, and `docs/tickers/` has no page for one). The thesis uses no edge of the graph.

## The exact rule

- Tickers: F2, D2, E2, E1 and E3 from football-data.co.uk, on pre-closing odds.
- Table, leader and run-in: as in `football-leader-fade-run-in`. The table is each division's table for the season from the league matches before the match date, with 3 points a win and 1 a draw, ordered by points, then goal difference, then goals scored. When the first two teams are level on all three, there is no leader and no bet. A season has `2 × (teams − 1)` rounds. The leader is in its run-in when it has played at least `run_in: 0.75` of them.
- Bet: in a match of the leader in its run-in, bet one unit on the leader to win. The draw and the opponent are never bet. Other matches aren't bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `run_in: 0.75`, `unit_stake: 0.01`, the same as the old unit. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, above the return of price-matched random bets, and above the return of backing the favourite. The mean closing line value is above 0.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A return between the favourite's return and 0 would say that the leader is priced about as well as any favourite, and that the old unit lost only to the margin and to the favourite–longshot bias.
