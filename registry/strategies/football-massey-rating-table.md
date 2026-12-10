# Back the team that an opponent-adjusted goal rating favours when the table favours its opponent

Draw `draw-1210053610`: a revise draw for a daily strategy in the sports betting market, of `football-goal-difference-table`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-goal-difference-table`), the second.

## In brief

- **Claim:** A goal rating adjusted for the opponents played measures strength better than points, so the odds follow the table too closely when the two disagree.
- **Rule:** Bet one unit on the team with the higher least-squares goal rating and the fewer points per match, at the best pre-match price.
- **Result:** Sharpe +0.01 and +1.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 22%; rejected.

## What failed before

`football-goal-difference-table` backed the team with the better goal difference per match and the fewer points per match. Its return per unit staked was +1.26%, but its deflated Sharpe ratio was 0.91, below the level of 0.95, and its mean closing line value was -1.18%. Its write-up names what it did without: goal difference per match and points per match were raw, and did not adjust for the strength of the opponents played so far, which differs most early in the season. A team that has played the strong teams of its league has a worse raw goal difference than its strength, and the rule could back the team whose goal difference came from a soft schedule. This revision addresses that one gap. It keeps the divisions, the price, the stake and the 10-match minimum. It does not keep only the divisions or sides that did well, because those splits were found after the test.

## The claim

A team's goal rating, adjusted for the opponents it has played, measures its strength better than its points do. When that rating and the league table disagree about two teams, the odds follow the table too closely. So back the team with the higher rating and the fewer points per match, at the best pre-match price among individual bookmakers. Over the Bundesliga (D1), Serie A (I1), Serie B (I2), La Liga (SP1), the Segunda División (SP2) and the Greek Super League (G1), the return per unit staked is above 0.

## The mechanism

The mechanism is the one of `football-goal-difference-table`. Points depend on how a team's goals fall across its matches, and their extra variation over goal difference is mostly chance (Heuer and Rubner 2009). The table is what the public reads, and a bookmaker shades its prices toward the side the public backs. The rating adds one correction: a goal difference earned against weak teams counts for less than one earned against strong teams. The ones who lose to the rule are the bettors who back the team that is higher in the table, at a price that does not see that its points ran ahead of its goals, or that its goals came against weak teams.

## The sources

- Heuer, A. and Rubner, O. (2009), "Fitness, chance, and myths: an objective view on soccer results", The European Physical Journal B 67, 445 to 458, doi:10.1140/epjb/e2009-00024-8, arXiv:0803.0614. It finds that goal difference is a better measure of a team's fitness than points. Its main data are the Bundesliga from 1987/88 to 2007/08, so its sample end is 2008. Its publication is given as 2009, as in `football-goal-difference-table`. It is the main source, so the spec's `source` keeps its dates. Literature issue #1596.
- Massey, K. (1997), "Statistical models applied to the rating of sports teams", honours thesis, Bluefield College. It rates teams by least squares on the margins of their games, so that each team's rating less its opponent's, plus a home advantage, fits each game's margin. It is the method of the rating here, not a test of a betting rule. The rule here is this unit's own.
- `football-goal-difference-table`: the rule that this revises, and its result.

## What the dependency graph says

The graph's edges are between price series. The football divisions are match files with no daily price, so the graph has no edge on them. The thesis uses none.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- The records: before each match date, for each division's season, this season's league matches that were played before the date. From them, each team's points per match (3 for a win, 1 for a draw) and the matches it played.
- The rating: on those matches, the least-squares fit of each match's goal difference (home goals less away goals) to the home team's rating, less the away team's rating, plus one home advantage for the division's season. The ratings sum to 0. A team's rating is in goals per match against an average team on a neutral ground. The fit uses no earlier season.
- The disagreement: both teams have played at least 10 matches this season. One team's rating is at least 0.2 more than its opponent's, and its points per match are fewer than its opponent's.
- Bet: one unit, 1% of the bankroll, on that team to win, home or away, at the best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Draws, and matches where the two agree, are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_matches: 10`, `min_rating_gap: 0.2`, `unit_stake: 0.01`. They are the values of `football-goal-difference-table`, with the rating in place of the raw goal difference per match. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above +1.26%, the result of `football-goal-difference-table`, and a mean closing line value above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. The revision adds nothing if its return per unit staked is at or below +1.26%. It is weakened if the return is above 0 to 2008, the source's sample end, but not after it. Bookmakers price matches with goal-based models that already adjust for the opponents, so a loss close to the random-bet margin is the likely result if the market reads the rating.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 1,223 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +0.21% | Random bets: -9.2%; the favourite at the average price: -5.4%; `football-goal-difference-table`: +1.26% |
| Mean closing line value | -1.27% | 42.9% of 651 bets with a closing price beat it |
| Bankroll Sharpe ratio | +0.01 | `football-goal-difference-table`: +0.06 |
| Max drawdown | -22.3% | `football-goal-difference-table`: -38.8% |
| Deflated Sharpe ratio | 0.49 | Level 0.95, over 2 trials |
| Sharpe ratio after 2008 | +0.07 | Cash: +2.94 |

The deflated Sharpe ratio, StepM, the position check (a mean gross exposure of 0.25%), the pool check, the closing line value and the log and Brier scores against the closing odds failed. The look-ahead oracle, the excess after costs, the betting margin and the betting benchmarks passed. The return is above the random-bet reference (p = 0.013), but that is the margin that the best price saves, not an edge on the match.

The thesis did not hold. The return per unit staked is above 0, but below the +1.26% of the raw goal difference, so the opponent adjustment added nothing. The deflated Sharpe ratio is far below the level. The closing line value is below 0, as it was before: the closing odds moved away from the team that the rating favoured. After the source's sample end (the `after the source` check), the Sharpe ratio was +0.07, and the mean excess over cash was below 0.

The result fits the refutation that the thesis named: the market already prices goals with models that see the opponents, so the disagreement with the table is not a mispricing that the market leaves. Rerunning the family left `football-goal-difference-table` rejected, with its record now counting 2 trials.

## What the unit did without

- The rating reads only this season's league matches, and none from the season before, so it is noisy for the first months. The 10-match minimum is the one of `football-goal-difference-table`, not a value tuned for a fit.
- Goal differences are not capped, so one heavy win moves a rating as much as several close ones.
- No expected-goals or shots data for these divisions, which would rate strength with less luck than goals. `understat-xg` stays under `wanted`.

## The literature issues opened

- Massey, K. (1997), "Statistical models applied to the rating of sports teams", #2497.
- Heuer and Rubner (2009) is already open, #1596.
