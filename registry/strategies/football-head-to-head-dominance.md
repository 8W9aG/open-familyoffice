# Back the team that dominated its last five league meetings with the opponent

## In brief

- **Claim:** A team that won at least 4 of its last 5 league meetings with today's opponent, which won none, wins more often than its price says.
- **Rule:** Bet 1% at the best pre-match price on that dominant team to win, in the thirteen registered divisions.
- **Result:** Sharpe -0.30 and -4.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 78.5%; rejected.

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

## Result

### The test

`scripts/backtest.py football-head-to-head-dominance` replayed the rule on the thirteen divisions' match tables, with one trial. The record (`backtests/football-head-to-head-dominance.json`) runs from 11 August 2000 to 31 May 2026, over 6,353 match days.

| Measure | Value |
| --- | --- |
| Bets | 7,370, about 285 a year |
| Return per unit staked | -1.9% |
| A year | -4.9%, against bills' +1.9% |
| Sharpe | -0.30 |
| Maximum drawdown | 78.5% |
| Deflated Sharpe ratio | 0.066, against the level 0.95 |
| Closing line value | -1.3%, with 43.2% of bets above the close |
| Price-matched random bets | -9.0% |
| Log score, mean odds against the close | 1.008 against 1.004 |

The verdict is **rejected**. The deflated Sharpe ratio, StepM, the excess over cash and the drawdown cap failed. The rule beat the price-matched random bets, which return -9.0%, because it backs mostly favourites, and favourites lose less of the margin than long shots. The spec has no `source`, so the record has no after-the-source check.

### The splits

I made these splits from a replay of the same rule on the same matches. It gives the harness's 7,370 bets and -1.9%. "Priced" is the dominant team's mean market probability. "Break-even" is the mean of 1 over the price bet. The control is every home and away team of the thirteen divisions, in every match with prices, at the same side of a market probability of 0.5.

| Span or group | Bets | Return per unit | Won | Priced | Break-even |
| --- | --- | --- | --- | --- | --- |
| Aug 2000 to May 2026 | 7,370 | -1.9% (SE 1.2) | 54.8% | 53.2% | 55.5% |
| Aug 2000 to Jul 2012 | 2,736 | -4.0% (SE 2.1) | 50.5% | 49.2% | 52.2% |
| Aug 2012 to Jul 2019 | 2,210 | -0.5% (SE 2.2) | 57.0% | 55.4% | 57.0% |
| Aug 2019 to May 2026 | 2,424 | -0.7% (SE 2.0) | 57.8% | 55.8% | 57.8% |
| Dominant team priced at 0.5 or more | 4,110 | -0.4% (SE 1.1) | 69.3% | 66.5% | 69.5% |
| Control: every team priced at 0.5 or more | 45,713 | | 62.3% | 59.6% | |
| Dominant team priced under 0.5 | 3,260 | -3.7% (SE 2.4) | 36.6% | 36.6% | 37.8% |
| Control: every team priced under 0.5 | 220,479 | | 30.9% | 31.5% | |

| Division | Bets | Return per unit |
| --- | --- | --- |
| E0 | 1,079 | -1.1% (SE 2.7) |
| E1 | 541 | -0.5% (SE 5.4) |
| E2 | 382 | -6.0% (SE 6.3) |
| E3 | 423 | -0.4% (SE 6.6) |
| D1 | 777 | -1.8% (SE 3.5) |
| D2 | 203 | +4.4% (SE 9.1) |
| I1 | 928 | -2.6% (SE 3.1) |
| I2 | 172 | -3.0% (SE 10.2) |
| SP1 | 1,010 | -0.9% (SE 3.2) |
| SP2 | 181 | -25.5% (SE 9.3) |
| F2 | 196 | -6.6% (SE 9.2) |
| G1 | 540 | -5.3% (SE 3.5) |
| P1 | 938 | +3.5% (SE 2.6) |

### Did the thesis hold?

No. The dominant teams won 54.8% of their matches against a price of 53.2%, 1.6 points more. But that is the favourite-longshot bias, not a matchup. A dominant team priced at 0.5 or more beat its price by 2.8 points, and every team priced at 0.5 or more beat its price by 2.7 points. A dominant team priced under 0.5 won exactly as often as its price said, and every team priced under 0.5 won 0.6 points less often than its price; that difference is under one standard error of the dominant teams' win rate (about 0.8 points). So a run of five results against one opponent adds nothing that the price misses, and the best price still leaves the bet 0.7 points short of break-even. The return per unit staked was below 0 in each of the three spans and in eleven of thirteen divisions. D2 (+4.4%, SE 9.1) and P1 (+3.5%, SE 2.6) are inside two standard errors of 0, and with thirteen divisions one of them above 0 by chance is expected.

The closing line value is -1.3%, and only 43.2% of the bets beat the closing price. So the late money moved a little away from the dominant team, not toward it. With the two revenge units, this is the third rule in this registry that finds no head-to-head effect in football prices, either as an anchor or as a matchup.

### What it had to do without

- **A measure of style.** The rule infers a matchup from results, which are mostly noise over five matches. Data on each team's pressing, possession and set pieces would test the matchup directly. It is recorded under `wanted` in the spec.
- **Cup and European meetings.** The store holds only league matches, so a meeting in a cup does not count.
- **Team names across countries.** A pair is matched by the two names, in any division. Two clubs with the same name in two countries never meet in a league, so this does not join meetings wrongly in these divisions.

### Literature

The rule is this unit's own, and no source was read. So this unit opens no literature issue.
