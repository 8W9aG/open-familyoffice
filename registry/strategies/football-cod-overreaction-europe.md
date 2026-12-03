# Back teams whose last month ran below their odds, outside England

Draw `draw-1203055729`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## The claim

The rule of `football-cod-overreaction` failed in England: -1.4% per unit staked, with a deflated Sharpe ratio of 0.24. Its write-up named the divisions as one thing it did without. The paper pools 20 European divisions, and England is where `football-favourites-best-price` also found the market close to efficient. This revision runs the same rule, with no change, on the six other divisions of the paper's data that the registry has: the Bundesliga (D1), Serie A (I1), Serie B (I2), La Liga (SP1), the Segunda División (SP2) and the Greek Super League (G1). The claim: in these divisions, a team whose points over its last five league matches are in the lowest eighth of what its odds implied is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

The mechanism is the parent's. Bettors read a bad run as a bad team, when much of it is chance. They leave the team, and bookmakers lengthen its odds to balance their books. The team's true chance has changed less than its price. The bettors who chase form lose to the rule. Divisions with less money and less attention, such as the second divisions and the Greek league, should correct this less, because fewer informed bettors move the price back.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 up to the end of the 2017/18 season, 136,011 matches. Its sample end is given as the end of the 2017/18 season, so the split is at 2018, as in the parent. It pools the divisions, and found a profit for low-COD teams at home and away.
- `football-cod-overreaction`: the same rule on E0 to E3. Rejected, -1.4% per unit staked, -2.4% to 2018 and +0.8% after it.
- `football-favourites-southern-europe` and `football-relegation-sensitive-games-second-divisions`: other units on these divisions and the same best-price rule for the bet.

## The exact rule

The rule is the parent's, with no change. Only the divisions differ.

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange.
- The COD statistic of a team before a match: take its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes. Normalise each match's best prices to probabilities by dividing each `1/O` by their sum. The points of each match are 3, 1 or 0 with those probabilities. The exact distribution of the total over the 5 matches is found by convolution. COD is `P(total < actual) + 0.5 P(total = actual)`. A team with fewer than 5 matches in the season, or with a match among its last 5 that lacks best prices, has no COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `α = 0.125`, at its best price, and on the away team when its COD is below 0.125, at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`, the parent's values. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, and above the parent's -1.4% in England, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it, or if it is above 0 only in one or two of the six divisions.
