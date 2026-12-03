# Back the team with more rest

Draw `draw-1203173443`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the days between each team's league matches, which change from week to week.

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
