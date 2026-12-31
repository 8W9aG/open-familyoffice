# Back the television-slot underdog when a soft price beats Pinnacle's fair odds

Draw `draw-1231231938`: a revise draw for a daily strategy in the sports betting market, of `football-tv-slot-underdogs`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-tv-slot-underdogs`), the second. The first trial's result stays published.

## What failed before, and what this revision changes

`football-tv-slot-underdogs` backed the underdog in each E0, E1 and E2 match played nearly alone on a Friday or a Monday. It lost 5.1% per unit staked over 1,509 bets. Three things failed:

1. **The price.** The rule took any price, and the mean margin was 7.1%. The mean closing line value was -3.1%.
2. **The test of the mechanism.** The claim is that a bookmaker shades its price toward the favourite in a television slot. The parent bet on every slot match, shaded or not. On average, the underdog won as often as in other matches.
3. **The size of the sample.** Three divisions gave about 60 bets a year.

This revision keeps the slot, the side and the stake. It makes two changes:

- **A price check.** It bets only when a soft bookmaker pays more than Pinnacle's fair odds. That is where the claimed shading would show. The fair odds take Pinnacle's margin out with Shin's method, not by scaling. Scaling gives a longshot too high a probability, and `football-winter-break-form-pinnacle-value` blamed its loss on that.
- **More divisions.** It reads the twelve divisions of the `football-divisions` basket, because leagues outside England also move single matches to a Friday or a Monday for television. The check removes most bets, so three divisions would leave too few.

## The claim

In a league match played nearly alone on a Friday or a Monday, a bet on the underdog returns more than its cost when its best soft price is above Pinnacle's fair odds. The return per unit staked is above 0. It is also above the return of the same check on the underdogs of all other matches.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin. So its price with the margin taken out is a good estimate of the true probability. The soft bookmakers serve mostly recreational bettors. A match alone on the evening's screen draws more of those bettors, and they back the favourite and the better-known club. A soft bookmaker that balances its book then shortens the favourite and lengthens the underdog. Pinnacle doesn't follow, because informed bettors would take the wrong price. The losers are the soft bookmaker with the long price, and the bettors who back the favourite with it.

The case against it is strong:

- The parent found no sign of the bias on average. Its later half, 2013 to 2026, lost 9.4% a bet, and Pinnacle's odds exist only in those years.
- The check may do all the work. Then a television slot is no better than any other match. The comparison with other matches tests this.
- A soft price above Pinnacle's can be an old price, and not a shaded one. The files take the odds of a Monday match on the Friday before.

## The sources

No paper in `docs/literature/` tests televised matches, and this unattended run read no web page. So the spec sets no `source`, and the backtest has no window after a source.

- **`football-tv-slot-underdogs`** (this repo, rejected): the parent, whose result chose the two changes. That is hindsight, and the family's trial count carries it.
- **`football-pinnacle-value-all-outcomes`** (this repo, rejected): the same kind of check on every outcome of 22 divisions had a Sharpe ratio of +0.94. This was known before this thesis. So a return above 0 is no surprise here, and the comparison with other matches is the test of the slot.
- **`football-winter-break-form-pinnacle-value`** (this repo, rejected): the check with scaled odds, mostly on underdogs, lost 4.4% per unit.
- **Štrumbelj (2014)** ([review](../../docs/literature/shin-betting-odds.md)): Shin's method against scaling.
- **football-data.co.uk** ([review](../../docs/literature/football-data.md)): the time of the odds, and Pinnacle's odds, which start in 2012/13 and are "systematically out of date" from 23 July 2025.

## What the dependency graph says

Nothing. `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` name no football division. The research reports on D1, D2, I1, SP1 and SP2 name no edge either. The thesis uses no edge, and it takes no idea from a report.

## The exact rule

- **Tickers:** the `football-divisions` basket (E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), from football-data.co.uk, on pre-closing odds.
- **Television slot:** as in the parent. The match's date is a Friday or a Monday, and its division has at most `max_matches: 2` fixtures on that date.
- **Fair probabilities:** Pinnacle's (`PS`) pre-closing home, draw and away odds, with the margin taken out by Shin's method.
- **Underdog:** the team, home or away, with the lower fair probability. When the two are equal, there is no bet.
- **Best price:** the highest price on the underdog among the individual bookmakers of `football_favourites_best_price.BOOKS`, other than Pinnacle.
- **Bet:** one unit, 1% of the bankroll, on the underdog to win, when the best price times its fair probability is above 1 (`min_edge: 0.0`). Draws, favourites and other matches are not bet.
- **No bet** when Pinnacle has no full set of prices, when no soft bookmaker has one, or when the match is played on or after 23 July 2025.
- **Forecast for the scoring checks:** the fair probabilities, else the mean odds across the bookmakers.
- **Benchmark:** cash. **Horizon:** daily, as drawn.
- **Parameters:** `max_matches: 2` and `unit_stake: 0.01` from the parent, and `min_edge: 0.0` from the units with the same check. No other value is run.

## The result expected, and what refutes it

Expected: 300 to 1,000 bets, all from 2012/13 to 2024/25. A return per unit staked from 0% to +5%, with a standard error near 6%. So even a true edge will probably fail the deflated Sharpe ratio. The mean closing line value should be above 0.

The claim is refuted if any of these holds:

- The return per unit staked is at or below 0.
- The mean closing line value is at or below 0.
- The return per unit staked is no higher than that of the same check on the underdogs of all other matches, over the same divisions and dates. Then the television slot adds nothing to the price check.
