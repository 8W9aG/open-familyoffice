# Back the team with the lighter match load

Draw `draw-1211230903`: a revise draw for a weekly strategy in the sports betting market, on `football-rest-advantage`. This thesis was written before any test. It is a new trial in the family of `football-rest-advantage`, whose result stays published. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the league matches of each team in the last two weeks, which change from week to week.

## In brief

- **Claim:** A team with at least 2 more league matches than its opponent in the last 14 days is tired, and the odds don't price it.
- **Rule:** Bet one unit at the best pre-match price on a team with at most 2 league matches in 14 days against an opponent with at least 4.
- **Result:** Sharpe -0.07 and +1.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 21%; rejected.

## What failed, and what this revision changes

`football-rest-advantage` backed a team with 7 to 14 days of rest against an opponent with at most 4. It lost 3.2% per unit staked and 2.3% on the closing line. It was rejected. The odds priced the gap since the last match, which is the easiest number to see.

That rule read one gap only. The study it rested on, Dupont et al. (2010), is about players who played two matches a week for a run of weeks, not about one short gap. A short gap after a normal week is a small load. The load that injures players is a run of matches. This revision reads the load: the number of league matches that each team played in the last 14 days. A team with a backlog of rescheduled matches can play 4 in 14 days while its opponent plays the normal 2. The days since the last match can be equal for both teams, so the old rule did not see this. The count over two weeks is harder to see than the date of the last match, so the odds may price it less.

## The claim

When one team played at least 4 league matches in the 14 days before a match, and its opponent played at most 2, the team with the lighter load wins more often than its odds say. So back that team, one unit, at the best pre-match price among individual bookmakers. Over the ten registered divisions, the return per unit staked is above 0.

## The mechanism

A run of two matches a week makes players tired and injured (Dupont et al., 2010). A manager then rotates the squad or plays tired players. A backlog comes from matches that were postponed for weather, for a cup tie or for a ground problem, and that the league puts in midweek. Bettors look at the table, the form and the last result. Few count the matches of the last two weeks. If the odds don't price the backlog, the team with the lighter load is too long. The ones who lose to the rule are the bettors who back the team with the backlog at a price that assumes a normal load.

## The sources

- Dupont, G., Nedelec, M., McCall, A., McCormack, D., Berthoin, S. and Wisløff, U. (2010), "Effect of 2 soccer matches in a week on physical performance and injury rate", American Journal of Sports Medicine 38(9), 1752 to 1758, doi:10.1177/0363546510361236. It supports the mechanism only. It does not test betting odds, so the spec gives no `source` and the backtest is not split at a date.
- Scoppa, V. (2015), "Fatigue and team performance in soccer: evidence from the FIFA World Cup and the UEFA European Championship", Journal of Sports Economics 16(5), 482 to 507, doi:10.1177/1527002513502794. It finds that the days of rest did not change the results of national teams in tournaments. It is a counter-claim: fewer days of rest may not matter on the pitch.
- Lopez and Bliss (2024), arXiv 2408.10867, on the American NFL: the point spread takes in the publicly known rest. It is the counter-claim that a market can price rest. It notes that no study has tested the odds against differences in rest in other sports.
- `football-rest-advantage`: the rule that this revision changes. Its best price and its divisions are kept, so the two results compare.

## What the dependency graph says

The graph holds price series of markets, not football matches. The ten divisions are not in it, so the thesis uses no edges.

## The exact rule

- Tickers: D1, D2, E0, E1, E2, E3, F2, G1, I1 and I2 from football-data.co.uk, on pre-closing odds. They are the tickers of `football-rest-advantage`.
- Load: for each team, the number of its league matches in the same division and season that were played from 1 to `window_days: 14` days before this match. The data have only league matches, so a cup or European match is not counted.
- Light team: a team with a load of at most `light_max: 2`, whose opponent has a load of at least `heavy_min: 4`. The gap is then at least 2 matches in 14 days. A team with no earlier match in the season has a load of 0. A match is bet only when both teams played at least one earlier match in the season, so the first match of a season isn't bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`).
- Bet: one unit, 1% of the bankroll, on the light team, home or away, at its best price. The draw and the heavy team are not bet. A match with no light team is not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 14`, `light_max: 2`, `heavy_min: 4`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the light team, and a mean closing line value above 0, as the market learns of the backlog late. Few matches qualify, mostly in the English Football League, where a postponed match is played again in midweek.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened, but the mechanism supported, if the light team loses less per unit staked than the rested team of `football-rest-advantage` (-3.2%).

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 6,009 match dates, with 657 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -2.0% | Random bets: -8.7%; the favourite at the average price: -5.8% |
| Mean closing line value | -2.0% | 37.6% of 311 bets with a closing price beat it |
| Bankroll Sharpe ratio | -0.07 | +1.1% a year, against bills' +1.9% a year |
| Max drawdown | -20.8% | — |
| Deflated Sharpe ratio | 0.21 | Level 0.95, over 2 trials |
| Mean gross exposure | 0.11% | The harness's least is 1% |

The claim is refuted: the return per unit staked is below 0, and the bets lost on the closing line, so the market did not learn of the backlog late. The weak form holds only on its face. The light team lost 2.0% per unit staked, less than the 3.2% of the rested team in `football-rest-advantage`. But one bet's return has a standard deviation of about 1.3 units, so over 657 bets the standard error of the return is about 5 points. The gap of 1.2 points is noise, and so is the gap to random bets, whose p-value is 0.10. Every side at the best price loses about 2% to 5% per unit staked (`football-midweek-away`), and this rule lost no more than that.

The rule bet 657 times in 26 seasons, about 25 times a season. It held a bet on 6% of match dates, so its bankroll earned mostly the bill rate, and the position check failed.

The family's other member, `football-rest-advantage`, was run again on the same data. Its bets and its return are the same. Its deflated Sharpe ratio fell from 0.06 to 0.02, as it now counts 2 trials. Its verdict stays rejected.

## What it did without

- **Cup and European matches.** The files hold only league matches. In the top divisions, most of the extra load comes from cups and Europe, so the rule sees almost none of it there. The bets came from the backlogs of rescheduled league matches, mostly in the lower divisions. A list of every competitive match of each club would count the load properly. It stays under `wanted`.
- **Minutes played.** The load counts the team's matches, not the minutes of its players. A manager who rotates the squad spreads the load, and the rule can't see it.
- **A source that tests the odds.** No paper that the search found tests whether football odds price rest or fixture congestion. Lopez and Bliss (2024) say the same of the studies that they read.

## Literature

- Dupont et al. (2010), the recovery between two matches in a week (#1744).
- Lopez and Bliss (2024), the rest advantage in the NFL and the point spread (#1745).
- Scoppa (2015), fatigue and the results of national teams in tournaments (#2753).
