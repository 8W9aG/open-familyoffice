# Back the team that goal difference favours when the table favours its opponent

Draw `draw-1203063617`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## In brief

- **Claim:** Goal difference measures strength better than points, so the odds follow the table too closely when the two disagree.
- **Rule:** Bet one unit on the team with the better goal difference per match and the fewer points per match, at the best pre-match price.
- **Result:** Sharpe +0.06 and +2.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 39%; rejected.

## The claim

A team's goal difference measures its strength better than its points do. When the league table and goal difference disagree about two teams, the odds follow the table too closely. So back the team with the better goal difference per match and the fewer points per match, at the best pre-match price among individual bookmakers. Over the Bundesliga (D1), Serie A (I1), Serie B (I2), La Liga (SP1), the Segunda División (SP2) and the Greek Super League (G1), the return per unit staked is above 0.

## The mechanism

Points depend on how a team's goals fall across its matches. A team that wins 1-0 and loses 0-4 has the same points as one that wins 4-0 and loses 0-1, but its goal difference is worse, and its points owe more to luck. Heuer and Rubner (2009) find in the Bundesliga that goal difference is the better measure of a team's fitness, and that the points' extra variation is mostly chance. The table is what the public reads, and a bookmaker shades its prices toward the side the public backs. The ones who lose to the rule are the bettors who back the team that is higher in the table, at a price that does not see that its points ran ahead of its goals.

## The sources

- Heuer, A. and Rubner, O. (2009), "Fitness, chance, and myths: an objective view on soccer results", The European Physical Journal B 67, 445 to 458, doi:10.1140/epjb/e2009-00024-8, arXiv:0803.0614. Its abstract says: "We argue that the goal difference is a better measure for the overall fitness of a team than the number of points." Its main data are the Bundesliga from 1987/88 to 2007/08, so its sample end is 2008. The arXiv version was first posted on 5 March 2008 and last revised on 20 March 2009; the journal gives 2009, so the publication is given as 2009. The paper tests no betting rule. The rule here is this unit's own.
- `football-cod-overreaction-europe`, `football-promoted-away-start` and their siblings: the same best-price bet and the same divisions outside England.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- The records: before each match date, for each team, this season's league matches in the division that were played before the date. From them, the goal difference per match (goals scored less goals conceded, over matches played) and the points per match (3 for a win, 1 for a draw).
- The disagreement: both teams have played at least 10 matches this season. One team's goal difference per match is at least 0.2 more than its opponent's, and its points per match are fewer than its opponent's.
- Bet: one unit, 1% of the bankroll, on that team to win, home or away, at the best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange. Draws, and matches where the records agree, are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_matches: 10`, `min_gd_gap: 0.2`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value above 0, since the closing odds should move toward the team that goal difference favours as the market learns.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 to 2008, the source's sample end, but not after it. Bookmakers price matches with goal-based models, so a loss close to the random-bet margin is the likely result if the market already reads goal difference.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 1,148 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.26% | Random bets: -7.9%; the favourite at the average price: -4.6% |
| Mean closing line value | -1.18% | 42.5% of 602 bets with a closing price beat it |
| Bankroll Sharpe ratio | +0.06 | — |
| Max drawdown | -38.8% | — |
| Deflated Sharpe ratio | 0.91 | Level 0.95, over 1 trial |
| Sharpe ratio to 2008 / after 2008 | +0.42 / +0.19 | Cash: +6.38 / +2.94 |

The deflated Sharpe ratio, StepM, the position check (a mean gross exposure of 0.24%), the closing line value and the log and Brier scores against the closing odds failed. The look-ahead oracle, the excess after costs, the betting margin and the betting benchmarks passed.

The thesis did not hold on its own terms. The return per unit staked is above 0, and above the random-bet and favourite references, but the deflated Sharpe ratio is below the level. The closing line value is below 0, against the thesis: the closing odds moved away from the team that goal difference favoured, not toward it. After the source's sample end (the `after the source` check), the return stayed above 0 but was smaller.

A diagnostic outside the harness replayed the same rule on the same matches and found the same 1,148 bets and the same return. It split the return per unit staked as follows.

| Bets | Count | Return per unit staked |
| --- | --- | --- |
| To 2008 / after 2008 | 345 / 803 | +2.2% / +0.9% |
| Home team backed / away team backed | 581 / 567 | +6.1% / -3.7% |
| Bundesliga (D1) | 223 | -15.5% |
| Serie A (I1) | 160 | +1.3% |
| Serie B (I2) | 198 | -2.5% |
| La Liga (SP1) | 257 | +2.3% |
| Segunda División (SP2) | 210 | +20.5% |
| Greek Super League (G1) | 100 | +2.8% |

The gain comes mostly from the Segunda División. In the Bundesliga, the source's own league, the rule lost 15.5% per unit staked. These splits were not chosen before the test, so they are not a new rule. A revision that keeps only SP2 or only home bets would be a fitted trial in this family.

## What the unit did without

- Only league matches are in football-data's files, so a team's record leaves out cup and European matches.
- Points per match and goal difference per match are raw. They don't adjust for the strength of the opponents played so far, which differs most early in the season.
- No expected-goals or shots data for these divisions, which would measure strength with less luck than goals.

## The literature issues opened

- Heuer and Rubner (2009), "Fitness, chance, and myths: an objective view on soccer results", #1596.
