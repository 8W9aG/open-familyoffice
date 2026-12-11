# Back last season's stronger team by goal difference in the first month of the new season

Draw `draw-1211013129`: a revise draw for a monthly strategy in the sports betting market, on `football-season-start-continuity`. This thesis was written before any test. It is the fourth trial in the family `football-season-start-reversion`, after `football-season-start-reversion`, `football-season-start-continuity` and `football-season-start-goal-difference`. It does not replace them, and their results stay published.

## The claim

In the first month of a season, the pre-match odds measure last season's strength mostly by last season's points. Goal difference is a better measure of strength than points. So when two teams' goal difference per match last season differs by 0.5 or more, back the team with the better goal difference, at the best pre-match price among the individual bookmakers. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0.

## What failed in the unit that this revises

`football-season-start-continuity` backed the team with 0.5 or more points per match more last season. It was rejected: it lost 4.2% per unit staked, with a mean closing line value of -1.4%. It lost less than random bets on the same matches (-8.2%), because it backed the shorter price, but it did not make money. Its bets included two kinds of team: teams that were strong, and teams that were lucky, with more points than their goal difference shows.

The third trial, `football-season-start-goal-difference`, backed only the teams on the other side of that luck: a better goal difference and fewer points. Its 193 bets returned +8.2% per unit staked, with a closing line value of -0.3%, but the deflated Sharpe ratio was 0.24 and it was rejected.

This revision keeps the continuity unit's question, which team was stronger last season, but measures strength by goal difference only. So it drops from the bets the lucky teams that the continuity unit backed, and it keeps the matches where both records agree. It makes many more bets than the third trial, so the test has more power. If the third trial's return came from goal difference, and not from chance in a few bets, this rule should also earn more than the continuity unit.

This idea comes from the earlier trials' results, so it carries hindsight. It is the fourth trial in the family, and the deflated Sharpe ratio counts all four. The parameters are the family's, and no other value is run.

## The mechanism

Points depend on how a team's goals fall across its matches, and the part of the points that the goal difference does not explain is mostly chance (Heuer and Rubner, 2009). Before a season has results, most bettors read last season's table. If the bookmakers shade their early prices toward the table, a team with a strong goal difference and a weaker table position is too long. The ones who lose to the rule are the bettors who back last season's table at the start of the next season.

The counter-claim is strong. Bookmakers price matches with goal-based models, so they likely read the goal difference already. In this registry, `football-goal-difference-table` applies a goal-difference rule in the middle of a season, and it was rejected. The continuity unit showed that most of the matches where one team is much stronger lose to the bookmakers' margin, and in most of those matches goal difference and points agree. So this rule may only repeat the continuity unit's loss.

## The sources

- Heuer, A. and Rubner, O. (2009), "Fitness, chance, and myths: an objective view on soccer results", The European Physical Journal B 67, 445 to 458, doi:10.1140/epjb/e2009-00024-8, arXiv:0803.0614. They argue that goal difference measures a team's fitness better than points. Their main data are the Bundesliga from 1987/88 to 2007/08, so the sample end is given as 2008. The journal gives 2009, so the publication is given as 2009. These are the dates that `football-season-start-goal-difference` and `football-goal-difference-table` give for the same paper. The paper tests no betting rule. The rule here is this unit's own.
- `football-season-start-continuity`: the unit that this revises.
- `football-season-start-goal-difference`: the third trial, which backed only the teams whose goal difference and points disagree.

## What the dependency graph says

The dependency graph and the ticker reports in `docs/tickers/` have no page for the football divisions, so the graph gives no edge between them. The thesis uses no edge.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All twelve are bet.
- Last season's record: a team's goal difference per match (goals scored less goals conceded, over matches played) over all its matches in the same division in the season before. A team that did not play in the same division the season before has no record, and its matches are not bet.
- Season start: the date of the division's first match in the season.
- First month: a match is in the first month when its date is fewer than `window_days: 31` days after the season start.
- Bet: in a first-month match where both teams have a record, when one team's goal difference per match last season is at least `min_gd_gap: 0.5` more than its opponent's, bet one unit on that team to win, home or away. Points are not read. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31` and `unit_stake: 0.01`, as the family uses, and `min_gd_gap: 0.5`, the family's gap of 0.5. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, above the continuity unit's -4.2%, and above the return of random bets on the same matches. The mean closing line value is above the continuity unit's -1.4%.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A return between the continuity unit's -4.2% and 0 says that goal difference is a better measure of strength than points, but that the odds already read it well enough to leave no edge after the margin. The claim is weakened if the return is above 0 to 2008, the source's sample end, but not after it.
