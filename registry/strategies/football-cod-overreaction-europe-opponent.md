## The claim

`football-cod-overreaction-europe` backed a team in a bad month in six divisions outside England, and lost 3.5% per unit staked. Its closing line value was -2.3%: after the Friday price, the team's odds lengthened further before kickoff. Each of the family's six trials found the same drift, from -1.0% to -2.4%. So the market did not overreact to the bad month by Friday. If it did anything, it underreacted, and it went on moving the price toward the opponent.

This revision takes the other side of the same matches. It backs the opponent of the team in a bad month, at the best Friday price.

The claim: in the six divisions D1, I1, I2, SP1, SP2 and G1, the opponent of a team whose last five matches ran in the lowest eighth of what its odds implied is priced too long on Friday, and backing it at the best price returns more than 0 per unit staked.

The idea comes from the family's results, not from a source. It is the seventh trial in the family, and the deflated Sharpe ratio counts it with the six others.

## The mechanism

The closing price holds more information than the Friday price: team news, injuries and the money of informed bettors arrive between the two. A team in a bad month may have a real problem, such as an injury or a dispute, that shows first in its results and then in the late news. The market prices it in only by kickoff. So the Friday price of the opponent is too long, and the price shortens before the match. A bet at the Friday price takes that move. The ones who lose to the rule are the bookmakers whose Friday prices lag, and the bettors who back the team in a bad month on Friday because they expect it to bounce back.

The opponents are mostly favourites, because the teams in a bad month were mostly longshots, with median odds of 3.01. The favourite-longshot bias puts less of the bookmakers' margin on favourites, so the bet does not pay the longshot cost that the parent paid.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209, published online on 2020-05-04. Its data run to the end of the 2017/18 season. It defines the COD statistic and finds the opposite of this claim: that teams with a low COD gave a profit. This trial tests its statistic in the other direction. The split for the `after the source` check stays at 2018, as in the family.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds overprice longshots and underprice favourites.
- The family's trials: `football-cod-overreaction` (closing line value -2.3%), `football-cod-overreaction-europe` (-2.3%), `football-cod-overreaction-deciles` (-2.1%), `football-cod-overreaction-season` (-2.4%), `football-cod-overreaction-favourites` (-1.0%) and `football-cod-overreaction-contrast`.
- `football-winning-streak-fade` backed the opponent of a team on a winning streak, and lost. So taking the other side of a form signal is not enough by itself. This claim needs the drift that the COD statistic found.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of D1, I1 or SP1 (`docs/tickers/D1.md`, `I1.md` and `SP1.md`). The graph reads daily series, and a match table is not one. The thesis uses no edge.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1, the parent's six divisions, on pre-closing odds.
- The COD statistic of a team before a match: as in the family, over its last `r = 5` league matches of the same season and division, each with best prices on all three outcomes.
- Bet: one unit, 1% of the bankroll, on the opponent of a team whose COD is below `α = 0.125`. When both teams have a COD below 0.125, the match is not bet. Draws are not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1, as in the family.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha: 0.125`, `unit_stake: 0.01`, the parent's values. No other value is run.

## The result expected, and what refutes it

Expected: a closing line value above 0, and a return per unit staked above 0, both before and after 2018.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the closing line value is above 0 but the return is not: then the drift is real, but it is smaller than the margin at the best price.
