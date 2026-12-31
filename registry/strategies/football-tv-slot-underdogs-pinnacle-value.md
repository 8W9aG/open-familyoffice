# Back the television-slot underdog when a soft price beats Pinnacle's fair odds

Draw `draw-1231231938`: a revise draw for a daily strategy in the sports betting market, of `football-tv-slot-underdogs`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-tv-slot-underdogs`), the second. The first trial's result stays published.

## In brief

- **Claim:** In a television slot, the underdog returns more than its cost when a soft bookmaker pays more than Pinnacle's fair odds.
- **Rule:** On a Friday or a Monday with at most 2 matches in a division, back the underdog when its best soft price beats Pinnacle's fair odds.
- **Result:** Sharpe -0.39 and -1.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 58.3%; rejected.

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

## The result

Rejected. The test was `uv run python scripts/backtest.py football-tv-slot-underdogs-pinnacle-value --family`, on 2000-08-11 to 2026-05-31, 6,312 match dates. The rule placed 543 bets, all from 2012 to 2025. Nothing in the rule changed after the thesis.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -15.3% (standard error 7.7%) | Price-matched random bets: -10.6% (p = 0.746); the favourite: -5.7%; the parent: -5.1% |
| Mean closing line value | +0.8% | 50.3% of the bets beat the closing price. The parent: -3.1% and 33.6% |
| Bankroll return a year | -1.7% | Bills: +1.9% |
| Bankroll Sharpe ratio | -0.39 | The parent: -0.22 |
| Max drawdown | -58.3% | Cap: 50%. The parent: -64.1% |
| Deflated Sharpe ratio | 0.010 | Level 0.95, over 2 trials |

The returns, the Sharpe ratio and the drawdown are net of costs and before UK tax. The rule also failed StepM, the excess after costs and tax, and the log and Brier scores against the closing price.

A diagnostic outside the harness replayed the same matches. It found the same 543 bets, the same -15.3% and the same +0.8%. It then ran the same check on the underdogs of all other matches. The implied rate is the mean of the fair probabilities.

| Underdogs | Bets | Mean odds | Won | Implied | Return per unit staked | Standard error | Closing line value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Television slot, price above fair (the rule) | 543 | 5.60 | 20.1% | 22.9% | -15.3% | 7.7% | +0.8% |
| Other matches, price above fair | 7,728 | 5.50 | 22.8% | 23.4% | -0.7% | 2.4% | +1.3% |
| Television slot, any price | 4,962 | 4.71 | 22.8% | 23.8% | -9.5% | 2.6% | -4.8% |
| Other matches, any price | 57,653 | 4.74 | 23.8% | 24.1% | -5.8% | 0.8% | -4.2% |

**The thesis did not hold.** Two of its three refuting conditions are met:

- **The return per unit staked is below 0.** It is two standard errors below, where the prices promised +3.0%.
- **The television slot adds nothing to the price check.** The same check on other matches returned 14.6 points more. The gap is 1.8 standard errors, with the bets taken as independent.

The third condition is not met. The mean closing line value is above 0, but it is below the +1.3% of other matches.

**What the changes did.** The check did its work on the price: the closing line value rose from -3.1% to +0.8%. It did not make a profit, in a slot or outside one. Shin's method left no gain on underdogs in other matches either (-0.7%). So the loss is not only the scaling error that the thesis named.

**What the test says about the mechanism.** Under the claim, soft prices above Pinnacle's should be more common in a slot. They are less common: 10.9% of the slot's underdogs passed the check, against 13.4% of the others. So there is no sign that soft bookmakers lengthen the underdog for television.

**What not to read into the result.** It is not evidence for backing the favourite in these matches. The underdogs won less often than their fair odds said, but that was seen after the test, and the shortfall is about 1.6 standard errors. By division, the return ran from -58.3% (F2, 31 bets) to +24.4% (G1, 26 bets). The standard errors there are from 19% to 49%, so these splits say nothing. The three divisions of the parent gave 102 bets and -3.0%, with a standard error of 19.8%.

## The family

The family `football-tv-slot-underdogs` now has two trials, and both records count 2. The parent's deflated Sharpe ratio fell from 0.129 to 0.073, and it is still rejected. Two trials found nothing for the underdog in a television slot, with or without a check on the price. Another trial needs new data, not another price rule.

## What the unit did without

- **A list of televised matches.** A Friday or a Monday with at most 2 matches is a proxy. It misses the televised matches of a Saturday or a Sunday, and it takes some matches that were rearranged for other reasons. The parent says that the data has no kick-off time. That is true only before 2019/20: football-data's files have one since then. A slot from kick-off times would cover about six seasons with Pinnacle's prices.
- **Pinnacle's prices before 2012/13 and after 22 July 2025.** The bankroll holds cash in those years, about half of the run.
- **The minute of each price.** A soft price above Pinnacle's can be an old one. The test can't tell it from a shaded one.
- **Stake limits.** The test assumes that each soft bookmaker takes each bet at its quoted price.

## Datasets that would help

Recorded under `wanted` in the YAML: the lists of televised matches in the twelve divisions, and the Betfair exchange's prices and volumes.

## Literature issues

None opened. The thesis cites two reviews that are already in `docs/literature/`, and the unattended run read no new source.
