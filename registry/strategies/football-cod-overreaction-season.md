# Back a team in a bad month whose season had met its odds

## The claim

`football-cod-overreaction-deciles` ran the paper's own cutoffs on six divisions outside England: the home team when its five-match COD is below 0.3, and the away team when it is below 0.2. It lost 2.3% per unit staked. Its home bets were at 0 (+0.3%) and its away bets lost 6.2%. Its closing line value was -2.1%: after the bet, the price moved further against the team before kickoff. That is what the market does to a team that is really getting worse, not to a team that had bad luck.

A bad month is an overreaction only when it is chance. A low COD does not tell chance from a real decline: an injury, a sold player, a new coach. This revision adds one condition that separates them. The team's matches of the season before the five-match window must have met their odds: their COD, over all of those earlier matches, must be at least 0.5. Then the bad month is a short run against a longer record that the market had priced right, and the claim is that it is chance. The claim: on the same six divisions (D1, I1, I2, SP1, SP2 and G1), with the paper's home and away cutoffs, backing only such teams at the best price returns more than 0 per unit staked.

The condition is chosen after the last trial's result: its negative closing line value suggested it. The deflated Sharpe ratio counts this trial with the family's five others.

## The mechanism

The mechanism is the family's. Bettors read a bad run as a bad team, when much of it is chance. They leave the team, and bookmakers lengthen its odds. The market's own price also learns from real news, and a real decline shows as a run that goes on. A team whose season so far met its odds has a longer record that says its true strength is near its price. A short bad run against that record is weak evidence of a decline, so a lengthened price is more likely to be an overreaction. The bettors who chase the last month's form lose to the rule. A team that was already below its odds before the month is left alone, because its bad month is more likely news that the market is right to price.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions up to the end of the 2017/18 season, so the split is at 2018, as in the rest of the family. With the whole season so far as the window, betting the lowest three COD deciles at home and the lowest two away made a profit over its sample. The text of the paper is not open. The rule is as `football-cod-overreaction`'s thesis gives the paper. The season condition is this unit's, not the paper's.
- The family's five trials: `football-cod-overreaction` (England, -1.4% per unit), `football-cod-overreaction-europe` (six divisions, -3.5%), `football-cod-overreaction-contrast` (ten divisions, -0.8%), `football-cod-overreaction-favourites` (twelve divisions, odds 2.0 or less, +2.8% a year) and `football-cod-overreaction-deciles` (six divisions, the paper's deciles, -2.3%).

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange.
- The month's COD: as in the family, over the last `window = 5` league matches of the same season and division, by convolution of the matches' normalised best prices. A team without 5 priced matches has no COD and is not bet.
- The season's COD: the same statistic over all of the team's earlier matches of the season, before those 5. A team with fewer than `min_prior = 5` earlier matches, or with an earlier match that has no prices, has no season COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its month's COD is below `alpha_home = 0.3`, and on the away team when its month's COD is below `alpha_away = 0.2`, each only when the team's season COD is at least `season_min = 0.5`, at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha_home: 0.3`, `alpha_away: 0.2`, `season_min: 0.5`, `min_prior: 5`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, before and after 2018, and a closing line value nearer 0 than `football-cod-overreaction-deciles`'s -2.1%.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 only before 2018, or if the return per unit staked is not above `football-cod-overreaction-deciles`'s -2.3% by more than one standard error.
