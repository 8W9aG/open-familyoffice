# Back the team with more rest

Draw `draw-1203173443`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the days between each team's league matches, which change from week to week.

## In brief

- **Claim:** A team that played 3 or more days later than its opponent is tired, and the odds don't price it, so the rested team is too long.
- **Rule:** Bet one unit at the best pre-match price on a team with 7 to 14 days of rest against an opponent with at most 4.
- **Result:** Sharpe -0.31 and -7.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 96%; rejected.

## The claim

When one team played its last league match at least 3 days later than its opponent did, and so has at most 4 days of rest against at least 7, the rested team wins more often than its odds say. So back the rested team, one unit, at the best pre-match price among individual bookmakers. Over the ten registered divisions, the return per unit staked is above 0.

## The mechanism

A footballer needs about 72 hours or more to recover from a match. Dupont et al. (2010) find that players of one club who played two matches a week got injured about six times more often than when they played one match a week, though their running did not change. A team that played 3 days ago also has less time to train and to plan for the opponent. The days between matches are public, but the odds are set mostly from strength, form and the home advantage. Most bettors look at the table and the recent results, not at the dates of the matches. If the odds don't price the difference in rest, the rested team is too long. The ones who lose to the rule are the bettors who back the tired team at a price that assumes a full week of rest.

A schedule makes the difference in rest. In the second divisions of Germany and France, a round runs from Friday to Monday, so a team that played on Monday can meet one that played on Friday a week before. In England, a postponed match is played again in midweek. These differences come from television and the weather, not from the teams' strength.

## The sources

- Dupont, G., Nedelec, M., McCall, A., McCormack, D., Berthoin, S. and Wisløff, U. (2010), "Effect of 2 soccer matches in a week on physical performance and injury rate", American Journal of Sports Medicine 38(9), 1752 to 1758, doi:10.1177/0363546510361236. It studies the players of one club over two seasons. It supports the mechanism only. It does not test betting odds, so the spec gives no `source` and the backtest is not split at a date.
- Lopez and Bliss (2024), arXiv 2408.10867, on the American NFL: the rest advantage after a bye week declined after 2011, and their model takes the point spread to hold the publicly known rest. It is the counter-claim: a market can price rest.
- `football-midweek-away`: the same best-price rule for the bet. Its diagnostic found that every side at the best price loses about 2% to 5% per unit staked, so the rule must beat that cost.

## The exact rule

- Tickers: D1, D2, E0, E1, E2, E3, F2, G1, I1 and I2 from football-data.co.uk, on pre-closing odds.
- Rest: for each team, the days from its last league match in the same division and season to this match. The data have only league matches, so a cup or European match is not seen. A team's first match of a season has no rest, and is not bet.
- Rested team: the team with rest from `rested_min: 7` to `rested_max: 14` days, whose opponent has rest of at most `tired_max: 4` days. The gap is then at least 3 days. The upper bound of 14 days leaves out matches after a winter break or an international break, where both teams are rested.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`).
- Bet: one unit, 1% of the bankroll, on the rested team, home or away, at its best price. The draw and the tired team are not bet. A match with no rested team is not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `tired_max: 4`, `rested_min: 7`, `rested_max: 14`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the rested team, and a mean closing line value above 0, as the market learns of the rest late.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened, but the mechanism supported, if the bets on the rested team lose less than random bets at the best price.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 6,009 match dates, with 5,693 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.2% | Random bets: -7.3%; the favourite at the average price: -5.0% |
| Mean closing line value | -2.3% | 37.7% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.31 | -7.5% a year, against bills' +1.9% a year |
| Max drawdown | -95.6% | — |
| Deflated Sharpe ratio | 0.06 | Level 0.95, over 1 trial |
| Mean gross exposure | 0.95% | The harness's least is 1% |

The claim is refuted: the return per unit staked is below 0, and the bets lost on the closing line, so the market did not learn of the rest late. The weak form holds only in part. The rested team lost less than random bets, but random bets are on the average price, and every side at the best price loses less (`football-midweek-away`).

A diagnostic outside the harness took the same 5,693 matches and the tired team's best price in each. Its counts are the unit's.

| Bet at the best price | Rested team | Tired team |
| --- | --- | --- |
| All matches | -3.2% | -4.6% |
| At home / away | -0.9% / -5.5% | -2.8% / -6.4% |
| To 2012 / from 2013 | -7.8% / +1.7% | -9.0% / +0.2% |
| E1 / E2 / E3 (935, 1,560, 1,400 bets) | +0.6% / -5.3% / -5.1% | +2.2% / -7.6% / -2.0% |
| F2 / D2 (740, 186 bets) | -6.9% / +9.0% | -13.7% / -10.0% |

The rested team beat the tired team by 1.4 points per unit staked. One bet's return has a standard deviation of about 1.3 units, so over 5,693 bets the standard error of that gap is about 2 to 3 points. The gap is noise. The split at 2013 was chosen after the test, and both sides gain from it: the best price got better as more bookmakers were in the files. No division was chosen from this table, and none will be.

## What it did without

- **Cup and European matches.** The files hold only league matches, so a team that played a cup match on Wednesday shows the rest from its last league match. Most rest gaps that the rule sees come from the league's own schedule, and most of the gaps that matter in the top divisions come from cups and Europe. This is why D1 had only 40 bets. A list of every competitive match of each club would measure rest properly.
- **Kickoff times.** Rest is counted in days, not hours. Kickoff times exist only from 2019/20.
- **A source that tests the odds.** No paper that the search found tests whether football odds price rest. The thesis rests on a study of injuries and on a counter-claim from the NFL.

## Literature

- Dupont et al. (2010), the recovery between two matches in a week (#1744).
- Lopez and Bliss (2024), the rest advantage in the NFL and the point spread (#1745).
