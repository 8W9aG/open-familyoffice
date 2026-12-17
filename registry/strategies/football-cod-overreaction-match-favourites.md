# Back the match favourite in a bad month

Draw `draw-1217194023`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction-favourites`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## The claim

`football-cod-overreaction-favourites` backs a team in a bad month when its best price is 2.0 or less. Its thesis said that such a team "is still the favourite", but the cap of 2.0 tests a different thing. A price of 2.0 or less is a chance of about 50% or more. In a close match, the favourite has a chance of 40% to 50%, and its price is above 2.0, because the draw takes about a quarter of the chance. So the cap kept mostly home teams in uneven matches, 3,478 of the 4,006 bets, and left out most favourites away from home and most favourites in close matches. Its bets returned +0.96% per unit staked, under one standard error above 0.

This revision tests the thesis as it was stated. It backs a team in a bad month when the team is the favourite of the match: when its best price is shorter than its opponent's best price. No fixed cap is used.

The claim: on the twelve registered divisions, a team whose last five matches ran in the lowest eighth of what its odds implied, and whose best pre-match price is shorter than its opponent's, is priced too long. Backing it at the best price returns more than 0 per unit staked.

## The mechanism

It is the mechanism of `football-cod-overreaction-favourites`. Bettors read a run of results as a change in a team's strength, when much of it is chance. A team in a bad run is left, and its price lengthens. When the odds still make the team the stronger side, the bad run is more likely to be chance. The favourite-longshot bias puts less of the bookmakers' margin on the shorter side of a match. So the rule keeps the overreaction and leaves the longshots, which cost the family's first trials. The bettors who leave the team, or who back its opponent on the run, lose to the rule.

The change is in which teams count as favourites. In a close match, the shorter side is the favourite as surely as in an uneven one, so the mechanism applies to it too. The rule adds those bets, and the larger sample makes an edge of the size seen easier to tell from 0.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 to the end of the 2017/18 season. So its sample end is the end of the 2017/18 season, and the split is at 2018, as in the family. It defines the Combined Odds Distribution (COD) statistic. It finds that teams with a low COD gave a profit at home and away.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds overprice longshots and underprice favourites.
- The family's seven trials. `football-cod-overreaction-favourites` returned +0.96% per unit staked on 4,006 bets, the family's only return above 0. Its away bets returned +3.68% on 528 bets, with a standard error of 3.64 points. That split was seen after its test, so it is not evidence here: this trial counts as one more trial of the family.
- The dependency graph: the football divisions have no daily bars, so the graph has no edges to or from them. The thesis uses no edge.

## The exact rule

- Tickers: all twelve registered football-data.co.uk divisions, E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1, on pre-closing odds, as in `football-cod-overreaction-favourites`.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes.
- Bet: one unit, 1% of the bankroll, on the home or the away team when its COD is below `α = 0.125` and its best price is strictly shorter than the opponent's best price. When the two best prices are equal, no team is the favourite, and no bet is made. Draws are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`. These are the earlier trial's values. No other value is run.

## The result expected, and what refutes it

Expected: more bets than the 4,006 of `football-cod-overreaction-favourites`, with more of them away. A return per unit staked above 0 and above that trial's +0.96%, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 but not above +0.96%, or above 0 after 2018 but not before it.
