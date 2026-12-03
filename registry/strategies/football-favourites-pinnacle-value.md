# Back southern European favourites only when the best price beats Pinnacle's fair odds

Draw `draw-1203032301`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-southern-europe`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## What failed before

`football-favourites-southern-europe` backed a team in Serie A (I1), La Liga (SP1) or the Greek Super League (G1) when its best price among the individual bookmakers fell in Angelini and De Angelis's (2019) range for its league. It lost 1.2% per unit staked over 17,618 bets, with a deflated Sharpe ratio of 0.08, and no league was significantly above 0. Its mean closing line value was -1.2%: only 43.2% of bets beat the closing odds. So the rule took prices that the market then judged too short. The odds range picks a kind of team. It does not check that the price on the day is a good one.

This revision keeps the leagues and the ranges unchanged, so that nothing is fitted to the parent's result. It adds one check on the price: the best price must be above Pinnacle's fair odds for that team.

## The claim

In I1, SP1 and G1, a team whose best pre-match price falls in its league's range, and whose best price among the other bookmakers is above Pinnacle's margin-free odds, returns more than its cost. Over the three leagues, the return per unit staked is above 0, and the mean closing line value is above 0. The return stays above 0 after 2017, the end of the source's sample.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, and it moves its price when they bet. So its price, with the margin taken out, is a good estimate of the true probability. The other bookmakers in the file serve mostly recreational bettors. They move their prices more slowly, and some shade their prices on popular teams. When one of them offers more than Pinnacle's fair odds, the bet has positive expected value if Pinnacle's estimate is right. The bookmaker that posted the stale or shaded price loses to it. The favourite–longshot bias that Angelini and De Angelis found would add to that edge in these leagues, because it makes favourites' fair odds longer than their quoted odds.

The parent's negative closing line value says that the favourites the rule chose drifted out before kickoff. A bet that beats Pinnacle's fair price should beat the closing price more often, because Pinnacle's pre-closing price is closer to the close than the soft books' prices are.

## The sources

- **Angelini and De Angelis (2019),** "Efficiency of online football betting markets", *International Journal of Forecasting* 35(2), pp. 712–721. The leagues and the odds range for each league come from this paper (`docs/literature/football-betting-efficiency.md`). Its sample runs from August 2006 to February 2017, and it was published in 2019. The backtest is split at 2017, so the span after it is out of sample.
- **Joseph Buchdahl's articles on football-data.co.uk,** such as "Wisdom of Crowds", which use Pinnacle's margin-free odds as the fair price and test bets at other bookmakers' prices above it. Issue #682 reviews them. They state no single sample end or publication date that this thesis can use, so the split comes from the main source.
- **football-data.co.uk** (`docs/literature/football-data.md`): Pinnacle's odds are in the files from 2012/13, and are "systematically out of date" from 23 July 2025.

## The exact rule

- Tickers: I1, SP1 and G1 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match and Tuesday afternoon for a midweek one.
- Range check, as in the parent: the best home or away price among the individual bookmakers (`football_favourites_best_price.BOOKS`) falls in its league's range.
  - I1: 1.67 or less.
  - SP1: 1.09 to 3.12.
  - G1: 2.08 or less.
- Fair odds: Pinnacle's (`PS`) pre-closing home, draw and away odds, as probabilities scaled to sum to 1. The fair odds of an outcome are 1 over its scaled probability.
- Value check: the best price on that team among the bookmakers in `BOOKS` other than Pinnacle is above its fair odds (`min_edge: 0`, so any excess counts).
- Bet: one unit, 1% of the bankroll, at that best non-Pinnacle price, with that bookmaker. Draws are not bet.
- No bet when Pinnacle has no full set of prices, or when the match is played after 22 July 2025, from which Pinnacle's odds in the files are out of date.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds across `BOOKS`, as in the parent.
- Benchmark: cash. The backtest is split at the source's sample end, 2017.

## The result expected, and what refutes it

Expected: far fewer bets than the parent, from 2012/13 only, and a mean closing line value above the parent's -1.2%. The return per unit staked is expected near 0 or slightly above it. Pinnacle's pre-closing price is not its closing price, and the soft books may limit the bettors who win.

The claim is refuted if the return per unit staked is at or below 0, if it is at or below 0 after 2017, if the mean closing line value is at or below 0, or if the deflated Sharpe ratio is below the harness's level.
