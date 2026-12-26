# Back a promoted club's opponent when the best price beats Pinnacle's fair odds

Draw `draw-1226211834`: a revise draw for a monthly strategy in the sports betting market, of `football-promoted-club-fade`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-promoted-away-start`), the third.

## What failed before

`football-promoted-club-fade` backed the opponent of every newly promoted club in twelve divisions. It lost 3.7% per unit staked over 32,306 bets, and the bankroll fell by 100%. Two things failed:

1. **The price.** The direction was right, but weak. Backing the promoted club lost 6.1% per unit, and backing its opponent lost 3.7%, so the opponent's side was the better one. But the rule took any price, and the mean margin was 7.5%. The mean closing line value was -2.3%. A small bias can't pay that margin on every match.
2. **The number of bets.** The rule placed about 1,250 bets a season at 1% of the bankroll each. With a loss on each unit, that many bets ruins the bankroll.

This revision keeps the side and changes one thing, the price that it accepts. It bets only when a soft bookmaker offers more than Pinnacle's fair odds. That addresses both faults: the price is no longer above cost by default, and most matches have no bet.

## The claim

In a league match between a newly promoted club and a club that is not, a bet on the other club returns more than its cost when its best soft price is above Pinnacle's margin-free odds. The return per unit staked is above 0, and it is above the return of the same price check on matches between two clubs that stayed in their division.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin. So its price with the margin taken out is a good estimate of the true probability. The soft bookmakers serve mostly recreational bettors. Those who back a club on the story of its rise make its price too short, and a soft bookmaker that shades toward them makes the opponent's price too long. The check finds the matches where that happened by enough to pay the margin. The losers are the soft bookmaker with the shaded price, and the bettors who back the promoted club.

The case against it. First, the check may do all the work. Then a promoted club's match is no better than any other, and the unit is only a small sample of a value rule. The comparison with clubs that stayed tests this. Second, scaling Pinnacle's implied probabilities to sum to 1 gives a longshot too high a probability (`docs/literature/shin-betting-odds.md`). An opponent away from home is often not the favourite, so some bets will pass the check with no edge.

## The sources

- **The D2 report** (`docs/tickers/D2.md`, sections 4 and 8, `data_through: 2026-05-17`). It found that clubs new to D2 from the third tier won less often than priced. The idea carries hindsight up to that date, so the spec sets `source` with `sample_end: 2026-05-17`. The report states no publication day apart from its data date, so the spec gives none. The whole test is before the source's date, so no window is left after it.
- **`football-promoted-club-fade`** (this repo, rejected): the parent, whose result chose the side and the change. That is hindsight too, and the family's trial count carries it.
- **`football-favourites-pinnacle-value-all-divisions`** (this repo, rejected): the same price check on match favourites returned +2.7% per unit staked over 8,284 bets, and failed only the deflated Sharpe ratio. **`football-draws-pinnacle-value`** (this repo, rejected): the same check on draws returned +2.1%. These results were known before this thesis. So a return above 0 is no surprise here, and the comparison with clubs that stayed is the test of the promoted club.
- **Štrumbelj (2014)** ([review](../../docs/literature/shin-betting-odds.md)): the error of proportional scaling.
- **football-data.co.uk** ([review](../../docs/literature/football-data.md)): Pinnacle's odds start in 2012/13 and are "systematically out of date" from 23 July 2025.

## What the dependency graph says

Nothing. The graph `registry/graphs/all.json` has no football division, as the D2 report's section 4 says: it reads daily series, and a match table is not one. The thesis uses no edge.

## The exact rule

- **Tickers:** E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, G1 and P1, from football-data.co.uk, on pre-closing odds, as in the parent.
- **Newly promoted club:** as in the parent. It is a club in this season's division that played no match in the same division the season before, and no match in the division above it. Without the matches of those divisions in the season before, no club is promoted.
- **Fair odds:** Pinnacle's (`PS`) pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1.
- **Best price:** the highest price on the opponent among the individual bookmakers of `football_favourites_best_price.BOOKS`, other than Pinnacle.
- **Bet:** one unit, 1% of the bankroll, on the opponent to win, home or away and in every round, when that best price is above its fair odds (`min_edge: 0`). A match between two promoted clubs is not bet. Draws, promoted clubs and all other matches are not bet.
- **No bet** when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- **Forecast for the scoring checks:** Pinnacle's scaled probabilities when it has prices, else the mean odds across the bookmakers.
- **Benchmark:** cash. **Horizon:** monthly, as drawn.
- **Parameters:** `min_edge: 0.0` and `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: bets from 2012/13 to 2024/25 only, far fewer than the parent's 32,306. A return per unit staked from 0% to +4%, and a mean closing line value above 0.

The claim is refuted if any of these holds:

- The return per unit staked is at or below 0.
- The mean closing line value is at or below 0.
- The deflated Sharpe ratio, over the family's three trials, is below the harness's level.
- The return per unit staked is no higher than that of the same check on both teams in each match between two clubs that stayed, over the same divisions and dates. Then the promoted club adds nothing to the price check.
