# Back last season's unlucky team in the first month of the new season

Draw `draw-1210074707`: a revise draw for a monthly strategy in the sports betting market, on `football-season-start-reversion`. This thesis was written before any test. It is the third trial in the family `football-season-start-reversion`, after `football-season-start-reversion` and `football-season-start-continuity`. It does not replace them, and their results stay published.

## The claim

At the start of a season, the odds follow last season's table. But points are a noisy measure of strength, and goal difference is a better one. When last season's goal difference and last season's points disagree, the team with the better goal difference and the fewer points was unlucky. Its strength is more than the table shows. So in the first month of a season, back that team to win. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0.

## What failed before, and how this revision addresses it

The parent backed every team with 0.5 or more fewer points per match last season. Its claim was that strength regresses to the mean over the summer. But it measured last season's strength only by points, so it backed weak teams and unlucky teams together. It lost 12.3% per unit staked, and most of its prices were long, so the favourite-longshot bias added to its loss. The revision `football-season-start-continuity` backed the other team of the same matches, and it also lost (-4.2%). So last season's points gap, read alone, gives no edge in either direction.

This revision does not use the size of the points gap. It uses only the part of last season's points that luck explains: the disagreement between points and goal difference. It backs a team only when its goal difference was better than its opponent's and its points were fewer. So it does not back a team that was simply weak, and it does not take the longest prices as a rule.

## The mechanism

Points depend on how a team's goals fall across its matches. A team that wins three matches 1-0 and loses one 0-4 has 9 points and a goal difference of -1. A team that wins one 4-0 and loses three 0-1 has 3 points and a goal difference of +1. Over a season, the goal difference measures strength better, and the points' extra variation is mostly chance (Heuer and Rubner, 2009). Before a season has results, the table is the information that most bettors read. If a bookmaker shades its prices toward the side that the public backs, the team that was high in the table with a weak goal difference is too short, and its opponent is too long. The ones who lose to the rule are the bettors who back last season's table at the start of the next season.

The counter-claim: bookmakers price matches with goal-based models, so they likely read last season's goal difference already. In this registry, `football-goal-difference-table` applies the same disagreement in the middle of a season, with this season's records. It returned +2.0% a year with a Sharpe of +0.06, and was rejected. So the in-season edge, if it exists, is small. The start of a season is when the odds have the least new information, so the effect should be largest then, if it exists at all.

## The sources

- Heuer, A. and Rubner, O. (2009), "Fitness, chance, and myths: an objective view on soccer results", The European Physical Journal B 67, 445 to 458, doi:10.1140/epjb/e2009-00024-8, arXiv:0803.0614. They argue that goal difference measures a team's fitness better than points. Their main data are the Bundesliga from 1987/88 to 2007/08, so the sample end is given as 2008. The journal gives 2009, so the publication is given as 2009. These are the dates that `football-goal-difference-table` gives for the same paper. The paper tests no betting rule, and it tests no rule at the start of a season. The rule here is this unit's own.
- `football-goal-difference-table`: the same disagreement, read in the middle of a season.
- `football-season-start-reversion` and `football-season-start-continuity`: the parent and the earlier revision.

## What the dependency graph says

The dependency graph and the ticker reports in `docs/tickers/` have no page for the football divisions, so the graph gives no edge between them. The thesis uses no edge.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All twelve are bet.
- Last season's record: for each team, over all its matches in the same division in the season before, its points per match (3 for a win, 1 for a draw) and its goal difference per match (goals scored less goals conceded, over matches played). A team that did not play in the same division the season before (a promoted or relegated team) has no record, and its matches are not bet.
- Season start: the date of the division's first match in the season.
- First month: a match is in the first month when its date is fewer than `window_days: 31` days after the season start.
- Bet: in a first-month match where both teams have a record, when one team's goal difference per match last season is at least `min_gd_gap: 0.2` more than its opponent's, and its points per match last season are fewer than its opponent's, bet one unit on that team to win, home or away. The draw, the other team, and the matches where the records agree are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31` and `unit_stake: 0.01`, as the family uses, and `min_gd_gap: 0.2`, as `football-goal-difference-table` uses. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of random bets on the same matches. The mean closing line value is above that of the earlier two trials (-2.3% and -1.4%).

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. The claim is weakened if the return is above 0 to 2008, the source's sample end, but not after it. The rule will make few bets, likely a few hundred in 26 years, so the test has little power. The family now has three trials, and the deflated Sharpe ratio counts all three.
