# Back the opponent of the league leader in the last quarter of the season

Draw `draw-1210175908`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, E2, E1 and E3. This thesis was written before any test. The rule bets only in the last quarter of each division's season, the run-in, which is the quarterly horizon. A betting strategy is replayed match by match, on match dates.

## The claim

In the last quarter of the season, the team at the top of its division's table is too short, so its opponent is too long. So in each match that the leader plays in the run-in, back the opponent to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (F2, D2, E2, E1 and E3), the return per unit staked is above 0.

## The mechanism

The leader is the most visible team of its division in the run-in. The press follows the title race, and casual bettors back the team they read about, and the team that has won most. A bookmaker that shades the price of the popular side takes more of their money at little risk. So the leader's price is shorter than its chance of winning, and the opponent's price is longer. The opponents may also play above their level against the leader, the match of their season, while the leader's points are mostly already won. The ones who lose to the rule are the bettors who back the leader because it leads.

Two things cut against the rule. First, the leader is usually the favourite, so the rule backs longer prices, and the favourite–longshot bias makes long prices lose more per unit than short ones (`docs/literature/football-betting-efficiency.md`, `docs/literature/favourite-longshot-bias.md`). Second, the table is public, and the odds already price a team's strength; similar rules on public records were rejected here (`football-heavy-win-fade`, `football-losing-streak`, `football-odds-beaters`). `football-match-significance` bets on which team still has something to win, which overlaps with the run-in, but it doesn't single out the leader.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`. This run is unattended, so no new source was searched for.

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): the calibration of football odds and the favourite–longshot bias in the best price, the main risk to a rule that backs longer prices.
- `docs/literature/favourite-longshot-bias.md`: the same bias across betting markets.
- `football-heavy-win-fade` and `football-match-significance` in this registry: a rule on a salient result, and a rule on the run-in.

## What the dependency graph says

Nothing. The graph has no node for a football division (`registry/graphs/all.json` names none, and `docs/tickers/` has no page for one). The rule reads only the matches before the date and the date's prices. The thesis uses no edge of the graph.

## The exact rule

- Tickers: F2, D2, E2, E1 and E3 from football-data.co.uk, on pre-closing odds.
- Table: each division's table for the season, from the league matches before the match date. A win gets 3 points and a draw 1. Point deductions aren't in the data. The order is points, then goal difference, then goals scored.
- Leader: the team first in that order. When two teams are level on all three, there is no leader, and no bet.
- Run-in: a season has `2 × (teams − 1)` rounds, where teams is the number of teams seen in the division's season. The leader is in its run-in when it has played at least `run_in: 0.75` of those rounds.
- Bet: in a match of the leader in its run-in, bet one unit on the leader's opponent to win. The draw and the leader are never bet. Other matches aren't bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `run_in: 0.75`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of a random bet at the same prices.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness can't tell from luck also doesn't support the claim. A mean closing line value below 0 would say that the odds move further toward the leader before kick-off, so the market doesn't overprice the leader by kick-off.
