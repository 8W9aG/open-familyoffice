# Back the team that a shrunk goal difference favours when the table favours its opponent

Draw `draw-1212090723`: a revise draw for a daily strategy in the sports betting market, on `football-goal-difference-table`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## In brief

- **Claim:** Goal difference shrunk toward last season's measures strength better than points, so the odds follow the table too closely when the two disagree.
- **Rule:** Bet one unit on the team with the better shrunk goal difference and the fewer points per match, at the best pre-match price.
- **Result:** Sharpe +0.15 and +2.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 30%; rejected.

## What failed before

`football-goal-difference-table` backed the team with the better goal difference per match and the fewer points per match. Its return per unit staked was +1.26%, but its deflated Sharpe ratio was 0.91, below the level of 0.95, and its mean closing line value was -1.18%. `football-massey-rating-table` adjusted the goal difference for the opponents played, and was also rejected, with a Sharpe ratio of +0.01.

Both rules read only this season's matches. After 10 to 20 matches, a team's goal difference per match is still mostly chance. Heuer and Rubner (2009) find in the Bundesliga that near 14 matches, the statistical noise in a team's goal difference is as large as the true spread between teams. They also find that a team's fitness changes mostly over the summer break, but that a large part of it carries over from one season to the next. So a rule that reads 10 matches of goal difference backs many teams whose good goal difference is luck, and the odds are right to ignore it. This revision addresses that one gap. It shrinks this season's goal difference toward last season's. It keeps the divisions, the price, the stake, the 10-match minimum and the 0.2 gap. It does not keep only the divisions or sides that did well, because those splits were found after the test.

## The claim

A team's goal difference per match this season, shrunk toward its goal difference per match last season, measures its strength better than its points do. When the league table and the shrunk goal difference disagree about two teams, the odds follow the table too closely. So back the team with the better shrunk goal difference and the fewer points per match, at the best pre-match price among individual bookmakers. Over the Bundesliga (D1), Serie A (I1), Serie B (I2), La Liga (SP1), the Segunda División (SP2) and the Greek Super League (G1), the return per unit staked is above 0.

## The mechanism

Points depend on how a team's goals fall across its matches, and goals depend on chance. Over a short run, a lucky team has the better points and the better goal difference. The shrunk estimate gives less weight to a short run and more weight to a full season of evidence. When the shrunk goal difference still says a team is better than its table position, the gap is less likely to be luck than in the earlier units. The table is what the public reads, and a bookmaker shades its prices toward the side the public backs. The ones who lose to the rule are the bettors who back the team that is higher in the table, at a price that does not see that its points ran ahead of its strength.

## The sources

- Heuer, A. and Rubner, O. (2009), "Fitness, chance, and myths: an objective view on soccer results", The European Physical Journal B 67, 445 to 458, doi:10.1140/epjb/e2009-00024-8, arXiv:0803.0614. Its Equation 8 shrinks a team's goal difference after N matches toward the mean by the factor a_N = σ²/(σ² + σ²_stat(N)). Section V.2 says: "For N≈14 the systematic and the statistical effects are the same." Section IV says: "it is by far the summer break rather than the time during a season where most changes happen to the fitness of a team." Its main data are the Bundesliga from 1987/88 to 2007/08, so its sample end is 2008. The arXiv version was first posted on 5 March 2008 and last revised on 20 March 2009; the journal gives 2009, so the publication is given as 2009. The paper tests no betting rule. The rule here is this unit's own. It is already open for review as #1596.
- `football-goal-difference-table` and `football-massey-rating-table`: the earlier trials of this family.

## What the dependency graph says

The dependency graph's edges are between price and economic series. The football divisions are match tables, not bars, so no edge predicts them (`docs/tickers/D1.md`, `docs/tickers/SP1.md`). The thesis uses no edge.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- The records: before each match date, for each team, this season's league matches in the division that were played before the date, and last season's league matches in the same division. From them, the goal difference per match and, for this season only, the points per match (3 for a win, 1 for a draw).
- The shrunk goal difference: (n × this season's goal difference per match + k × last season's goal difference per match) / (n + k), where n is the matches played this season and k is `prior_matches`, 14. The value 14 is the paper's number of matches at which noise and true spread are equal, so last season's record counts as much as 14 matches of this season.
- A fixture where either team did not play last season in the same division, such as a promoted team, is not bet.
- The disagreement: both teams have played at least 10 matches this season. One team's shrunk goal difference is at least 0.2 more than its opponent's, and its points per match this season are fewer than its opponent's.
- Bet: one unit, 1% of the bankroll, on that team to win, home or away, at the best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Draws, and matches where the records agree, are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_matches: 10`, `min_gd_gap: 0.2`, `prior_matches: 14`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value above 0, since the closing odds should move toward the team that the shrunk goal difference favours.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level, which now counts three trials in the family. It is weakened if the return is above 0 to 2008, the source's sample end, but not after it. Bookmakers price matches with goal-based models that already read last season, so a loss close to the random-bet margin is the likely result if the market already reads the shrunk goal difference.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 969 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +3.10% | Random bets at matched prices: -8.5%; the favourite at the average price: -5.4% |
| Mean closing line value | -0.42% | 48.0% of 546 bets with a closing price beat it |
| Bankroll Sharpe ratio | +0.15 | `football-goal-difference-table`: +0.06; `football-massey-rating-table`: +0.01 |
| Max drawdown | -30.1% | `football-goal-difference-table`: -38.8% |
| Deflated Sharpe ratio | 0.68 | Level 0.95, over 3 trials |
| Sharpe ratio to 2008 / after 2008 | +0.38 / +0.39 | Cash: +6.38 / +2.94 |

The deflated Sharpe ratio, StepM, the position check (a mean gross exposure of 0.20%), the closing line value and the log and Brier scores against the closing odds failed. The look-ahead oracle, the excess after costs, the betting margin and the betting benchmarks passed.

The thesis did not hold on its own terms. Every measure moved the way the thesis expected against the raw goal difference: the return per unit staked rose from +1.26% to +3.10%, the closing line value rose from -1.18% to -0.42%, and the drawdown fell. But the closing line value is still below 0, so the closing odds still moved away from the team that the rule backed. The deflated Sharpe ratio fell from 0.91 to 0.68, because the family now counts three trials and the Sharpe ratio is small. After the source's sample end (the `after the source` check), the Sharpe ratio was the same as before it, so the edge did not decay after publication, but it was small in both spans.

The rerun of the family with three trials left both earlier verdicts unchanged: `football-goal-difference-table` has a deflated Sharpe ratio of 0.50 and `football-massey-rating-table` 0.40, both rejected.

## What the unit did without

- The weight of last season, 14 matches, is the paper's crossover for the Bundesliga. It was not fitted to these divisions, and no other value was run.
- Promoted and relegated teams have no record last season in the same division, so their fixtures are not bet. This leaves out the teams whose strength changed most over the summer.
- Only league matches are in football-data's files, so a record leaves out cup and European matches.
- No expected-goals or shots data for these divisions, which would measure strength with less luck than goals, and need less of last season.

## The literature issues opened

None. The one source, Heuer and Rubner (2009), is already open as #1596.
