# Back last season's stronger team in the first month when the price beats Pinnacle's fair odds

Draw `draw-1227080453`: a revise draw for a monthly strategy in the sports betting market, on `football-season-start-goal-difference-gap`. This thesis was written before any test. It is the fifth trial in the family `football-season-start-reversion`. It does not replace the earlier four, and their results stay published.

## In brief

- **Claim:** In a season's first month, a bet on last season's stronger team returns more than its cost when its price beats Pinnacle's margin-free odds.
- **Rule:** Bet one unit on the team with 0.5 or more goals per match better goal difference last season, in twelve divisions' first 31 days, when its best soft price beats Pinnacle's fair odds.
- **Result:** Sharpe -0.00 and +1.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 10.7%; rejected.

## What failed before, and how this revision addresses it

`football-season-start-goal-difference-gap` backed the team with a goal difference 0.5 or more per match better last season, at any price. It lost 3.9% per unit staked on 3,108 bets. It chose better bets than chance: random bets at matched prices lost 8.1%, and the exposure null gave p = 0.043. But the mean margin was 7.5%, and the choice of team recovered only about half of it. The mean closing line value was -1.1%.

So the side was right but weak, and the price was wrong. This revision keeps the side, the window, the gap and the divisions. It changes one thing, the price that it accepts. It bets only when a soft bookmaker offers more than Pinnacle's odds with the margin taken out.

## The claim

In the first month of a season, a bet on last season's stronger team by goal difference returns more than its cost when its best soft price is above Pinnacle's margin-free odds. The return per unit staked is above 0. It is also above the return of the same price check on first-month matches between two teams of similar strength last season.

## The mechanism

Two effects must add up.

1. **The price.** Pinnacle takes large stakes from informed bettors at a low margin. So its price without the margin is a good estimate of the true probability. A soft bookmaker that offers more than that has made an error, or wants stakes on that side.
2. **The team.** At the start of a season there are no new results. If soft bookmakers then shade prices toward last season's points, or toward the hope that a weak team has improved, the team with the better goal difference is too long. Goal difference measures strength better than points (Heuer and Rubner, 2009).

The losers are the soft bookmaker with the wrong price, and the bettors who back a weak team on summer news.

The case against it is strong. First, the price check may do all the work. Then last season's record adds nothing, and the unit is a small sample of a value rule. The comparison with evenly matched teams tests this. Second, Pinnacle reads goal difference already, so a price above its fair odds holds all that the record says. Third, a soft price above Pinnacle's can be a stale price, taken before team news, that a bettor could not get.

## The sources

- **Heuer, A. and Rubner, O. (2009)**, "Fitness, chance, and myths: an objective view on soccer results", The European Physical Journal B 67, 445 to 458, arXiv:0803.0614. They argue that goal difference measures a team's fitness better than points. The sample end is 2008 and the publication is 2009, the dates that the rest of the family gives. The paper tests no betting rule. Pinnacle's prices start in 2012/13, so every bet of this unit comes after the source.
- **`football-season-start-goal-difference-gap`** (this repo, rejected): the unit that this revises. Its result chose the side and the change. That is hindsight, and the family's trial count carries it.
- **`football-promoted-club-fade-pinnacle-value`** (this repo, rejected): the same change to another weak rule. It raised the closing line value to +1.5%, but the bets still lost 2.2% per unit staked. **`football-favourites-pinnacle-value-all-divisions`** and **`football-draws-pinnacle-value`** (this repo, both rejected): the same check returned +2.7% on favourites and +2.1% on draws. These results were known before this thesis. So a small return above 0 is no surprise, and the comparison with evenly matched teams is the test of the record.
- **Štrumbelj (2014)** ([review](../../docs/literature/shin-betting-odds.md)): scaling the implied probabilities to sum to 1 gives a longshot too high a probability. Most of the teams backed here are favourites, so this error should be small.
- **football-data.co.uk** ([review](../../docs/literature/football-data.md)): Pinnacle's odds are "systematically out of date" from 23 July 2025.

## What the dependency graph says

Nothing. The graph has no football division, because it reads daily series and a match table is not one. The thesis uses no edge.

## The exact rule

- **Tickers:** E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds, as in the parent.
- **Last season's record:** a team's goal difference per match over all its matches in the same division the season before. A team that did not play there has no record, and its matches are not bet.
- **First month:** the match's date is fewer than `window_days: 31` days after the division's first match of the season.
- **Side:** the team whose record is at least `min_gd_gap: 0.5` above its opponent's, home or away.
- **Fair odds:** Pinnacle's (`PS`) pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1.
- **Best price:** the highest price on that team among the individual bookmakers of `football_favourites_best_price.BOOKS`, other than Pinnacle.
- **Bet:** one unit, 1% of the bankroll, on the team to win when the best price is above its fair odds (`min_edge: 0`). Draws and the other team are never bet.
- **No bet** when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- **Forecast for the scoring checks:** Pinnacle's scaled probabilities when it has prices, else the mean odds across the bookmakers.
- **Benchmark:** cash. **Horizon:** monthly, as drawn.
- **Parameters:** `window_days: 31`, `min_gd_gap: 0.5` and `unit_stake: 0.01` from the parent, and `min_edge: 0.0` from the sibling units. No other value is run.

## The result expected, and what refutes it

Expected: a few hundred bets, all from 2012/13 to 2024/25. A return per unit staked from 0% to +5%, and a mean closing line value above 0. So few bets give a wide error, so the deflated Sharpe ratio over five trials will probably fail.

The claim is refuted if any of these holds:

- The return per unit staked is at or below 0.
- The mean closing line value is at or below 0.
- The return per unit staked is no higher than that of the same price check on both teams in each first-month match where both have a record and the records differ by less than 0.5, over the same divisions and dates. Then last season's record adds nothing to the price check.

A return above 0 that fails the deflated Sharpe ratio does not support the claim either.

## The result

Rejected. The test was `uv run python scripts/backtest.py football-season-start-goal-difference-gap-pinnacle-value --family`, run on 2000-08-11 to 2026-05-31, 6,312 match dates. The rule placed 269 bets, from 2012 to 2024, against 3,108 for the parent.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | 0.0% (standard error 6.0%) | Random bets at matched prices: -7.9%; the favourite: -5.7%; the parent: -3.9% |
| Mean closing line value | +2.8% | 69.1% of the bets beat the closing price. The parent: -1.1% and 44.2% |
| Mean excess of the price over Pinnacle's fair odds | +1.6% | — |
| Bankroll return a year | +1.8% | Bills: +1.9% |
| Bankroll Sharpe ratio | -0.00 | The parent: -0.44 |
| Max drawdown | -10.7% | Cap: 50%. The parent: -66.2% |
| Deflated Sharpe ratio | 0.03 | Level 0.95, over the family's 5 trials |
| Exposure null | p = 0.168 | Percentile 0.83 of random bets with the same exposure |

The returns, the Sharpe ratio and the drawdown are net of costs and before UK tax. The rule also failed StepM, the excess after costs and tax, the pool check, and the log and Brier scores against the closing price.

The return is 0 to the cent, which looks like a fault but is not one. A diagnostic outside the harness replayed the same matches and found the same 269 bets. Of these, 147 won, and their decimal odds add up to exactly 269.00, the units staked.

The diagnostic then ran the same price check on other bets, over the same divisions and seasons. In "even" matches, both teams have a record and the records differ by less than 0.5.

| Bets in the first month | Bets | Mean odds | Return per unit staked | Standard error |
| --- | --- | --- | --- | --- |
| Stronger team, above Pinnacle's fair odds (the rule) | 269 | 1.96 | 0.0% | 6.0% |
| Stronger team, at or under the fair odds | 1,433 | 1.97 | -4.5% | 2.6% |
| Stronger team, any price (the parent, same seasons) | 1,702 | 1.97 | -3.8% | 2.4% |
| Both teams of even matches, above the fair odds | 721 | 3.26 | +6.3% | 6.1% |
| Weaker team, above the fair odds | 407 | 8.73 | -16.9% | 12.2% |

**The thesis did not hold.** Two of its three refuting conditions are met:

- **The return per unit staked is not above 0.** It is 0.
- **Last season's record adds nothing to the price check.** The same check on even matches returned 6.3 points more. That gap is under one standard error, with the bets taken as independent. So it does not show that the record hurts. It gives no sign that it helps.

The third condition is not met: the mean closing line value is above 0. The prices that the rule took were better than the closing prices, as in the sibling units.

**What the change did.** It cut the number of bets by 91%, and the drawdown fell from 66.2% to 10.7%. Over the same seasons, the return per unit staked rose from -3.8% to 0.0%. That is the direction that the thesis expected, but the rise is within the error.

**What the test can't say.** It has little power. The prices promised +1.6% per unit staked, and the standard error is 6.0%. At this spread of results, about 15,000 bets would put a return of +1.6% two standard errors above 0. The rule makes about 20 a season. So the result neither confirms nor excludes the small edge that the closing line value suggests.

**What not to read into the splits.** The diagnostic printed the rule's bets by division, season, venue and price. By division, the return ran from -52.0% (E3, 17 bets) to +70.8% (I2, 4 bets). The same rule after the first month returned +5.4% over 1,760 bets, at 2.1 standard errors. That is one of more than 40 lines, seen after the test, and it is outside this family's thesis.

**After the source.** The split is at 2008-12-31, the sample end of Heuer and Rubner (2009). The rule holds only cash before it, because Pinnacle's prices start in 2012/13. So every bet is out of the source's sample. After the split, the mean excess over bills is 0.000% a period.

## The family

The family `football-season-start-reversion` now has five trials, and all five records count 5. No verdict changed: the four earlier trials are still rejected. Only `football-season-start-goal-difference`, on 193 bets, has a return above 0. More trials in this family need new data on the teams' summer, not another price rule.

## What the unit did without

- **Pinnacle's prices before 2012/13 and after 22 July 2025.** The bankroll holds cash in those seasons, about half of the run.
- **Later soft prices.** The bets fell from 50 in 2014/15 to between 4 and 13 a season from 2019/20.
- **Summer transfers and coaching changes,** as for the rest of the family. Promoted and relegated teams have no record, so their matches are not bet.
- **Stake limits.** The test assumes that each soft bookmaker takes each bet at its quoted price.

**Datasets that would make it better** are under `wanted` in the spec: the Betfair exchange's prices, and each squad's market value at the start of each season.

## The literature issues opened

None. Heuer and Rubner (2009) is already #1596, and the other two sources have reviews in `docs/literature/`.
