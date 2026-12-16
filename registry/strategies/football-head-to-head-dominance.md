# Back the team that dominated its last five league meetings with the opponent

## Thesis

### Claim

In the thirteen registered divisions, a team that won at least 4 of its last 5 league meetings with today's opponent, while the opponent won none of them, wins more often than its price says. So one unit on that team to win, at the best pre-match price among the individual bookmakers, returns more than 0 a bet.

### Mechanism

A bookmaker's price comes mostly from a rating of each team's strength, and from the home advantage. A rating of that kind is additive: it gives each team one number, and the price of a match comes from the difference between the two numbers. It has no term for how two teams play against each other. But a matchup can matter in football: a team that presses high can beat a team that builds from the back more often than their two ratings say, and a tall team can beat a team that defends set pieces badly. If such effects are real and last for some seasons, they show up as a run of results between the same two teams. A price that comes from the two ratings alone misses them. Then the dominant team is too long, and the bettors who back the other team, or the draw, at the rating's price lose to the rule.

The opposite claim is also possible. Bettors may anchor on a run of results in the previews, and push the price of the dominant team too short. `football-reverse-fixture-revenge` and `football-reverse-fixture-revenge-favourites` tested the anchor on one result, the reverse fixture of the same season. They backed the team that lost it heavily, and both were rejected, with a closing line value below 0: the odds moved away from the earlier loser before kick-off. So the market did not overreact to one head-to-head result. This rule asks the next question: whether a run of five results carries information that the price does not use.

### Sources

The rule is this unit's own. This unattended run read no external page, and no page in `docs/literature/` studies head-to-head records. So the thesis has no source with a sample end or a publication date, and the spec sets no `source`.

Earlier units bear on parts of it:

- `football-reverse-fixture-revenge` and `football-reverse-fixture-revenge-favourites` used one meeting in the same division and season, and bet against its winner. This rule uses five meetings across seasons and divisions, and bets with the winner.
- `football-odds-beaters` backed a team whose points beat its prices over its last 19 matches against every opponent. This rule uses only the matches against one opponent.
- `football-elo-disagreement` and `football-elo-in-season` bet where a rating and the price disagree. Their ratings are additive, so they cannot see a matchup.

### The dependency graph

`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of any football division (E3's report, section 4; D1's report, section 4). The graph reads daily series, and a match table is not one. So the thesis uses no edge from the graph.

### Rule

- **Divisions:** the thirteen registered divisions: E0 to E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1. The draw suggested P1, F2, E3, D2 and E2, which few units use; all thirteen are in the test, so that a rare signal gives enough bets.
- **Meetings:** the league matches of the same two teams, at either ground, in any of these divisions and seasons, before the fixture's date. A meeting more than `max_days` = 2,190 days (about six years) before the fixture does not count, because squads and managers change.
- **Signal:** the last `meetings` = 5 such meetings. When one team won at least `min_wins` = 4 of them, and the other team won none, that team dominates. Fewer than 5 meetings in the window give no signal.
- **Bet:** one unit, 1% of the bankroll, on the dominant team to win, at the best pre-match price among the individual bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair exchange). The draw and the other team are not bet.
- **Forecast:** for the scoring checks, the mean of 1 over the pre-match odds across the same bookmakers, with the three means scaled to sum to 1.
- **No bet** on a match without a bookmaker that has all three prices.
- The horizon is monthly: a pair of teams meets about twice a season, so a bet on a pair comes about once in six months, and the rule as a whole bets each week. The benchmark is cash.

### Result expected, and what refutes it

The dominant team is most often the stronger team, and so most often the favourite. Favourites in these divisions, at the best price, lost about 0% to 2% a bet in `football-strong-favourites-other-divisions` and `football-big-club-favourites`. So a matchup effect must add about 1 to 2 points to the dominant team's chance to win for the bet to earn money. I expect a few hundred bets a year, and a return per unit staked from about -3% to +2%. A return per unit staked of 0 or less refutes the claim that the bet earns money. A closing line value below 0 says that the late money moves away from the dominant team, as it moved away from the earlier loser in the revenge units. A positive return that the deflated Sharpe ratio and StepM do not pass is too small to tell from noise.
