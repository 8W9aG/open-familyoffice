# Back a favourite in a bad month

Draw `draw-1203122800`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## The claim

The family's four trials back a team when its five-match COD statistic is low, at any price. All four lost. The first write-up found why most of the gain over random bets went: the teams in a bad month are mostly longshots, with median odds of 2.95 taken, and the favourite-longshot bias puts more of the bookmakers' margin on longshots. So two effects are mixed in each bet: the overreaction to a bad run, which the paper says pays, and the longshot bias, which costs. This revision removes the second. It bets on a team in a bad month only when the team is still the favourite at the best price.

The claim: on the twelve registered divisions, a team whose last five matches ran in the lowest eighth of what its odds implied, and whose best pre-match price is 2.0 or less, is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

Bettors read a run of results as a change in a team's strength, when much of it is chance. A team in a bad run is left, and its price lengthens. When the team is still the favourite, the bad run does not hide a lower true strength as easily: the odds still say it is the stronger side, and the run is more likely to be chance. The bettors who leave it, or who back its opponent on the run, lose to the rule. On a favourite, the bookmakers' margin is smaller, so less of the gap between the price and the true chance goes to the margin.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 to the end of the 2017/18 season. Its sample end is the end of the 2017/18 season, so the split is at 2018, as in the family. It defines the Combined Odds Distribution (COD) statistic and finds that teams with a low COD gave a profit at home and away. For fixed windows from 4 to 20 matches and cutoffs from 0.125 to 0.5, it found no robust difference from the whole-season window.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds overprice longshots and underprice favourites.
- `football-cod-overreaction` (England, -1.4% per unit staked, median odds 2.95), `football-cod-overreaction-europe` (six divisions, -3.5%), `football-cod-overreaction-contrast` and `football-cod-overreaction-deciles`: the family's trials, at any price.
- `football-favourites-best-price`: strong favourites (odds 1.67 or less) at the best price in England lost 1.8% per unit staked. So the bias alone does not pay, and this claim needs the COD statistic to add to it.

## The exact rule

- Tickers: all twelve registered football-data.co.uk divisions, E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1, on pre-closing odds. The paper pools its divisions. The price cap removes most of the family's bets, so the pool keeps the sample large.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes.
- Bet: one unit, 1% of the bankroll, on the home or the away team when its COD is below `α = 0.125` and its best price is at most `max_odds = 2.0`. Draws are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `max_odds: 2.0`, `unit_stake: 0.01`. The cutoff 0.125 is the first trial's. The cap 2.0 is chosen before the test: at 2.0 the price implies a chance of 50% or more before the margin, so the team is the favourite. No other value is run.

## The result expected, and what refutes it

Expected, from the paper and the bias: a return per unit staked above 0, above the family's -1.4%, and above the strong favourites' -1.8%, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it, or if it is not above the strong favourites' -1.8%.
