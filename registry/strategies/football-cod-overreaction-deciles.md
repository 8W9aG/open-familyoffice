# Back home teams in a bad month more widely than away teams, outside England

Draw `draw-1203064745`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction-europe`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## The claim

`football-cod-overreaction-europe` used one cutoff, the lowest eighth, for both teams, and lost 3.5% per unit staked in six divisions outside England. Its home bets returned +0.4% and its away bets -7.4%. The paper's own betting rule does not treat the two sides the same. It bets the lowest three COD deciles of the home team and only the lowest two of the away team. The family has not yet run that rule. This revision runs it, with the five-match window of the family, on the drawn unit's six divisions: D1, I1, I2, SP1, SP2 and G1. The claim: there, backing the home team when its COD is below 0.3, and the away team when its COD is below 0.2, at the best price, returns more than 0 per unit staked.

The choice of the paper's cutoffs is not free of the last trial's result. The last trial showed that the home side did better, and the paper's rule also favours the home side. The deflated Sharpe ratio counts this trial with the family's three others.

## The mechanism

The mechanism is the family's. Bettors read a bad run as a bad team, when much of it is chance. They leave the team, and bookmakers lengthen its odds. Home teams draw more of the casual money at their own ground and in their own region, so a home team's bad run may move its price more than an away team's run does. The away team's bad run is also partly the cost of travel, which the market prices. So the overreaction should be wider at home, and a wider cutoff there should still find value. The bettors who chase form lose to the rule.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 up to the end of the 2017/18 season. Its sample end is given as the end of the 2017/18 season, so the split is at 2018, as in the rest of the family. With the whole season so far as the window, betting the lowest three COD deciles at home and the lowest two away made a profit over its sample. For fixed windows from 4 to 20 matches, it found no robust difference from the whole-season window. The text of the paper is not open. This rule is as `football-cod-overreaction`'s thesis gives the paper.
- `football-cod-overreaction` (England, -1.4%), `football-cod-overreaction-europe` (six divisions, -3.5%; home +0.4%, away -7.4%) and `football-cod-overreaction-contrast` (ten divisions, -0.8%): the family's three trials.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange.
- The COD statistic: as in the family, over the last `r = 5` league matches of the same season and division, by convolution of the matches' normalised best prices. A team without 5 priced matches has no COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `alpha_home = 0.3`, and on the away team when its COD is below `alpha_away = 0.2`, each at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha_home: 0.3`, `alpha_away: 0.2`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, before and after 2018, with the home bets above the away bets.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 only before 2018, or if the home bets are above 0 but the whole rule is not.
