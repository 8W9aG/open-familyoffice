# Back the favourite in every division when the best price beats Pinnacle's fair odds

Draw `draw-1210011828`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-pinnacle-value`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`), the fifth.

## What failed before

`football-favourites-pinnacle-value` backed a team in I1, SP1 or G1 when its best price among the soft bookmakers fell in Angelini and De Angelis's (2019) odds range for its league and was above Pinnacle's margin-free odds. The price check worked on the price: the mean closing line value turned from the parent's -1.2% to +2.4%, and 65.2% of bets beat the closing odds. But the return per unit staked was -0.8% over 1,152 bets, with a standard error of about 2.8%. The expected edge, +1.8%, was inside one standard error, so the test could not tell the rule from a rule with no edge. The deflated Sharpe ratio was 0.46.

Two things limited it, and both come from the league ranges, not from the price check:

1. **Too few bets.** The ranges and the three leagues left 1,152 bets in 13 seasons. The test had no power to see an edge of 1% to 2%.
2. **The ranges were fitted to another sample.** Angelini and De Angelis found the ranges on 2006 to 2017 data, with pointwise bands. Spain's range ran up to odds of 3.12, well into underdogs, and Spain lost in every trial of the family.

`football-favourites-shin-consensus` kept the ranges, dropped Spain and used the market average in place of Pinnacle. It earned +6.45% per unit staked over 461 bets, but failed the deflated Sharpe ratio, StepM and the position gate. Its sample was smaller still.

This revision keeps the part that worked, the check against Pinnacle's fair odds, unchanged. It drops the part that the earlier trials could not support, the leagues and their ranges. It runs on all twelve registered divisions, and backs the match favourite whatever its price. It adds no parameter, and it chooses no league from the family's results.

## The claim

In the twelve registered football-data divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), a bet on the match favourite at the best soft bookmaker's price, placed only when that price is above Pinnacle's margin-free odds, returns more than its cost. The return per unit staked is above 0, and the mean closing line value is above 0.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin and moves its price when they bet. So its price, with the margin taken out, is a good estimate of the true probability. The soft bookmakers serve mostly recreational bettors, move their prices more slowly, and some shade their prices on popular teams. When one of them offers more than Pinnacle's fair odds, the bet has a positive expected value if Pinnacle's estimate is right. The soft bookmaker that posted the stale or shaded price loses to it.

The bet is on the favourite only. Scaling Pinnacle's implied probabilities to sum to 1 takes the margin from each outcome in proportion. Under the favourite–longshot bias, more of the margin is on the longshots (`docs/literature/shin-betting-odds.md`). So the scaled probability of a favourite is a little too low, and its fair odds a little too long. That makes the check strict for a favourite, so a bet that passes it has more edge than it shows. For a longshot the error goes the other way, and the check would pass bets with no edge. That is why the rule does not bet longshots.

## The sources

- **Joseph Buchdahl's articles on football-data.co.uk,** such as "Wisdom of Crowds". They use Pinnacle's margin-free odds as the fair price and test bets at other bookmakers' prices above it. Issue #682 reviews them. The site refused a connection when this thesis was written, so their sample end and publication date are not known here. The thesis gives neither, and the spec sets no `source` dates.
- **Angelini and De Angelis (2019),** `docs/literature/football-betting-efficiency.md`. The earlier trials took their league ranges from this paper. This revision drops the ranges.
- **Štrumbelj (2014),** `docs/literature/shin-betting-odds.md`: proportional scaling gives a favourite too low a probability, against Shin's method.
- **football-data.co.uk** (`docs/literature/football-data.md`): Pinnacle's odds are in the files from 2012/13, and are "systematically out of date" from 23 July 2025.

## What the dependency graph says

Nothing. The graph has no page for a football division (`docs/tickers/` has none), and the rule reads only the day's prices. The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match and Tuesday afternoon for a midweek one.
- Fair probabilities: Pinnacle's (`PS`) pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1, as in `football-favourites-pinnacle-value`.
- Favourite: the outcome with the highest fair probability. When it is the draw, there is no bet.
- Value check: the favourite's best price among the bookmakers in `football_favourites_best_price.BOOKS` other than Pinnacle is above its fair odds (`min_edge: 0`).
- Bet: one unit, 1% of the bankroll, at that best price, with that bookmaker. Draws are not bet.
- No bet when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds across `BOOKS`, as in the parent.
- Benchmark: cash. No `source` split, because no source date is known.

## The result expected, and what refutes it

Expected: far more bets than the parent's 1,152, from 2012/13 to 2024/25, and a mean closing line value above 0, as in the parent. The return per unit staked is expected small, from 0% to +2%, because the soft bookmakers' margins are 3% to 6% and Pinnacle's pre-closing price is not its closing price. With many more bets, the standard error should be near 1%, so a +2% edge could be told from 0.

The claim is refuted if the return per unit staked is at or below 0, if the mean closing line value is at or below 0, or if the deflated Sharpe ratio, over the family's five trials, is below the harness's level.
