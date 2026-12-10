# Back the favourite only when a soft bookmaker pays more than Pinnacle's own price

Draw `draw-1210043243`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-pinnacle-value`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## What failed before

`football-favourites-pinnacle-value` backed a team in I1, SP1 or G1 when its best soft price fell in Angelini and De Angelis's (2019) odds range for its league and was above Pinnacle's margin-free odds. The price check moved the mean closing line value to +2.4%. But the return per unit staked was -0.8% over 1,152 bets, with a standard error of about 2.8%. The mean excess of the price over the fair odds was +1.8%, so the expected edge was inside one standard error. Prices from VC that passed the check lost 33.3% over 61 bets: a price far from Pinnacle's may be a stale quote.

`football-favourites-pinnacle-value-all-divisions` dropped the league ranges and backed the match favourite in all twelve divisions. That gave 8,284 bets and +2.70% per unit staked (t +2.30), but the deflated Sharpe ratio was 0.415. Its own split by the excess over the fair odds showed that bets 1% or less above the fair odds, 44% of its bets, returned +0.57% (t +0.33). Those bets add variance and almost no return.

So what failed in `football-favourites-pinnacle-value` is the size of the bar. A price only just above Pinnacle's fair odds is inside the error of Pinnacle's pre-closing estimate, which moves before the kick-off. The check accepts bets whose edge cannot be told from that error.

**Hindsight.** The split of `football-favourites-pinnacle-value-all-divisions` by excess was seen before this thesis was written, and it suggested a higher bar. So this rule is a split found after a test. It is counted as a trial in the family, and the bar is not a number chosen from that split: it is Pinnacle's own price, which sets a different bar on each match.

## The claim

In the twelve registered football-data divisions, a bet on the match favourite at the best soft bookmaker's price, placed only when that price is above Pinnacle's own quoted price for the favourite, with its margin, returns more than its cost. It returns more per unit staked than `football-favourites-pinnacle-value-all-divisions`, with a higher deflated Sharpe ratio.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, so its price with the margin taken out is a good estimate of the true probability. Its own quoted price is the most that a sharp bettor can get from the sharpest bookmaker. A soft bookmaker that pays more than that price is not only above the fair odds: it is above the whole spread that Pinnacle keeps for its own error and its profit. That gap is larger than the drift of Pinnacle's price between the pre-closing time and the kick-off for most matches, so it is less likely to be noise. The soft bookmaker that posted the stale or shaded price loses to it.

The bar is set by Pinnacle on each match. When Pinnacle is less sure, as in lower divisions, its margin is wider and the bar is higher. The rule adds no parameter.

The bet is on the favourite only, as in `football-favourites-pinnacle-value-all-divisions`. Proportional scaling gives a favourite too low a probability under the favourite-longshot bias (`docs/literature/shin-betting-odds.md`), so the check is strict for a favourite and loose for a longshot.

## The sources

- **Joseph Buchdahl's articles on football-data.co.uk.** They use Pinnacle's price as the fair price and test bets at other bookmakers' prices above it. Issue #682 reviews them. They could not be read for this thesis (an unattended run reads no web pages), so their sample end and publication date are not known here. The thesis gives neither, and the spec sets no `source` dates.
- **Štrumbelj (2014),** `docs/literature/shin-betting-odds.md`: proportional scaling gives a favourite too low a probability.
- **football-data.co.uk** (`docs/literature/football-data.md`): Pinnacle's odds are in the files from 2012/13, and are "systematically out of date" from 23 July 2025.

## What the dependency graph says

Nothing. The graph has no page for a football division (`docs/tickers/` has none), and the rule reads only the day's prices. The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- Fair probabilities: Pinnacle's (`PS`) pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1.
- Favourite: the outcome with the highest fair probability. When it is the draw, there is no bet.
- Value check: the favourite's best price among the bookmakers in `football_favourites_best_price.BOOKS` other than Pinnacle is above Pinnacle's own pre-closing price for the favourite. It must be strictly above: a price equal to Pinnacle's has no bet.
- Bet: one unit, 1% of the bankroll, at that best price, with that bookmaker.
- No bet when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds across `BOOKS`, as in the parent.
- Benchmark: cash. No `source` split, because no source date is known.

## The result expected, and what refutes it

Expected: from a third to a half of the 8,284 bets of `football-favourites-pinnacle-value-all-divisions`, with a mean excess over the fair odds of 3% or more. The return per unit staked is expected from +3% to +6%, above that unit's +2.70%, with a mean closing line value above 0.

The claim is refuted if the return per unit staked is at or below +2.70%, if the mean closing line value is at or below 0, or if the deflated Sharpe ratio, over the family's trials, is below the harness's level.
