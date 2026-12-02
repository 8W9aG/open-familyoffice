# Back teams whose last month ran below their odds

Draw `draw-1202220230`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## The claim

Bettors overreact to a run of form. After a team gets fewer points than its odds said it would, the market prices it too long, and its next match offers good value. So back the home or away team, one unit, at the best pre-match price among individual bookmakers, when its points over its last five league matches of the season are in the lowest eighth of the points that its odds for those matches imply. Over the four English divisions, the return per unit staked is above 0.

## The mechanism

Prices in a fixed-odds market follow where the money goes. Bettors read a bad run as a bad team, when much of it is chance: the hot hand mistake, reversed. They leave a team after a bad month, and bookmakers lengthen its odds to balance their books. The team's true chance has changed less than its price. The ones who lose to the rule are the bettors who chase form, who take the short odds on the team in a good run and leave the long odds on the team in a bad one.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions, E0 to E3 among them, from 2005/06 up to the end of the 2017/18 season, 136,011 matches. Its sample end is given as the end of the 2017/18 season, so the split is at 2018. It defines the Combined Odds Distribution (COD) statistic: the quantile of a team's actual points over its last r matches in the distribution of points that the normalised odds of those matches imply, with ties counted half. The odds are the maximum over the bookmakers, normalised by the multiplicative method. With r the whole season so far, teams with a low COD gave a profit at home and away, and betting the lowest three deciles at home and the lowest two away made a profit over the whole sample. For fixed r from 4 to 20, and for cutoffs α of 0.125 to 0.5, it found no robust difference from the whole-season window.
- `football-favourites-best-price` and `football-odds-dispersion`: the same divisions and the same best-price rule for the bet. The favourite rule lost 1.8% per unit staked.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match.
- Best price: the highest odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten, Ladbrokes, VC Bet and the rest), not the `Avg` or `Max` summaries and not the Betfair exchange. This is the paper's maximum odds, without the exchange.
- The COD statistic of a team before a match: take its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes. Normalise each match's best prices to probabilities by dividing each `1/O` by their sum. The points of each match are 3, 1 or 0 with those probabilities. Find the exact distribution of the total over the 5 matches, by convolution, not by the paper's 512 simulations. COD is `P(total < actual) + 0.5 P(total = actual)`. A team with fewer than 5 priced matches in the season has no COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `α = 0.125`, at its best price, and on the away team when its COD is below 0.125, at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`. They are the paper's smallest cutoff and a window inside its tested range, chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, and above the -1.8% of the favourite rule, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2018 but not after it.
