# Back last season's stronger team by goal difference in the first month of the new season

Draw `draw-1211013129`: a revise draw for a monthly strategy in the sports betting market, on `football-season-start-continuity`. This thesis was written before any test. It is the fourth trial in the family `football-season-start-reversion`, after `football-season-start-reversion`, `football-season-start-continuity` and `football-season-start-goal-difference`. It does not replace them, and their results stay published.

## In brief

- **Claim:** In a season's first month, the odds give too little weight to the team with the better goal difference last season.
- **Rule:** Bet one unit at the best pre-match price on the team with 0.5 or more goals per match better goal difference last season, in the first 31 days of each season of twelve divisions.
- **Result:** Sharpe -0.44 and -3.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 66.2%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 match dates, with 3,108 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.9% | Random bets at matched prices: -8.1%; the favourite at the average price: -5.7% |
| Mean closing line value | -1.1% | 44.2% of the bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.44 | -3.4% a year, against bills' +1.9% a year |
| Max drawdown | -66.2% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over the family's 4 trials |
| Exposure null | p = 0.043 | Percentile 0.96 of random bets with the same exposure |
| Mean gross exposure | 0.5% | — |

The claim is refuted. The 3,108 bets on last season's better goal difference lost 3.9% per unit staked. That is a little less than the continuity unit's loss of 4.2%, and about half the loss of random bets at matched prices (-8.1%). The exposure null puts the return at its 96th percentile (p = 0.043), so the rule chose better bets than chance. But the bookmakers' mean margin is 7.5%, and the rule recovers only about half of it. The result is in the band that the thesis gave: goal difference is a slightly better measure of strength than points, but the odds already read it well enough to leave no edge after the margin.

The closing line value is -1.1%, against the continuity unit's -1.4%. Only 44.2% of the bets beat the close. So the late money did not move the odds toward the team with the better goal difference. The forecast, the mean pre-closing odds, also scores worse than the closing odds, as in every unit of the family.

**After the source.** The split is at 2008-12-31, the sample end of Heuer and Rubner (2009). Before it, the Sharpe ratio of the period returns is -0.30, over 2,056 periods. After it, over 4,256 periods, it is -0.25. The rule lost on both sides of the split.

**Against the family.** The four trials bet on the same first-month matches. Backing last season's weaker team by points lost 12.3% per unit staked, and backing the stronger team by points lost 4.2%. Backing the stronger team by goal difference loses 3.9%. Only the third trial, which backs a team only when its goal difference and its points disagree, made money (+8.2% on 193 bets), and its deflated Sharpe ratio was 0.24. This trial adds the matches where the two records agree, and those matches take the return back to the continuity unit's loss. So the third trial's return, if it is not chance, comes from the disagreement, not from goal difference as a measure of strength. The rerun of the family counts four trials in each member's record. No member's verdict changed.

## What the unit did without

- A source that tests the rule. Heuer and Rubner (2009) compare goal difference with points as a measure of strength, but they test no betting rule. The rule and its parameters are this unit's own. `min_gd_gap: 0.5` is the family's gap, and no other value was run.
- A better measure of strength than goal difference. Expected goals would separate a team's chances from its finishing, but football-data's files do not have them, and Understat starts in 2014/15.
- Summer transfers and coaching changes, as for the rest of the family. Promoted and relegated teams have no record in the same division, so their matches are not bet.
- Opening prices. football-data's files give a pre-closing and a closing price, not the prices of the first days of a season.

**Datasets that would make it better** are under `wanted` in the spec: Understat's expected goals, and each squad's market value at the start of each season.

## The literature issues opened

None. Heuer and Rubner (2009) is already #1596. No other source was cited.
