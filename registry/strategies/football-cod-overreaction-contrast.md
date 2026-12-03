# Back a team in a bad month against a team in a good one

Draw `draw-1203062607`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction-europe`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## The claim

The family's two trials back a team when its own COD statistic is low, and do not look at the opponent. Both lost: -1.4% per unit staked in England and -3.5% in six other divisions. In the second, the away bets lost 7.4%. Wheatcroft (2020) found that the price of a match reacts to the form of both teams. Its logistic regressions give each team's COD a significant coefficient, and its scatter plots of the two COD statistics (its Figures 10 and 11) show the biggest profits from the home team where the home COD is low and the away COD is high, and the reverse for the away team. This revision bets only on that contrast. The claim: on the ten registered divisions, a team whose last five matches ran in the lowest quarter of what its odds implied, against an opponent whose last five ran in the highest quarter, is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

Bettors read a run of results as a change in a team's strength, when much of it is chance. A team in a bad run is left, and a team in a good run is backed. When both happen in one match, both errors push the price the same way: the team in the bad run lengthens and its opponent shortens. The gap between the price and the true chance is then largest. The bettors who chase the hot team lose to the rule. A team's COD alone mixes matches where the opponent's form pulls the price back.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions over twelve seasons, from 2005/06 to 2017/18. Its sample end is the end of the 2017/18 season, so the split is at 2018, as in the family. Its Table 3 regresses an away win on the odds-implied probability and both COD statistics; the away COD has a negative coefficient and the home COD a positive one, and the model with both has the lowest AIC. Its Figures 10 and 11 colour each match by the mean profit of its neighbours in the plane of the two COD statistics, and the profit is highest where the backed team's COD is low and the opponent's is high. Its Section 8.2 finds no robust difference between fixed windows from 4 to 20 matches and the whole season, for cutoffs of 0.125, 0.25, 0.375 and 0.5.
- `football-cod-overreaction` (England, -1.4%) and `football-cod-overreaction-europe` (six divisions, -3.5%): the family's trials, on the team's own COD alone.

## The exact rule

- Tickers: all ten registered football-data.co.uk divisions, E0, E1, E2, E3, D1, I1, I2, SP1, SP2 and G1, on pre-closing odds. The paper pools its divisions, and the two earlier trials split them.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes. A team without it is not bet, and an opponent without it blocks the bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `α = 0.25` and the away team's COD is above `1 - α = 0.75`, at its best price. The same, the other way round, for the away team. Draws are not bet. At most one team is bet in a match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.25`, `contrast: true`, `unit_stake: 0.01`. The cutoff 0.25 is one of the paper's four, chosen before the test so that each side of the contrast is a quarter of the distribution. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, and above the family's -1.4% and -3.5%, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it, or if it holds at home and not away.
