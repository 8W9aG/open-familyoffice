# Back the favourite in every division when the best price beats Pinnacle's fair odds

Draw `draw-1210011828`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-pinnacle-value`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`), the fifth.

## In brief

- **Claim:** A favourite priced by a soft bookmaker above Pinnacle's margin-free odds returns more than its cost, in every division.
- **Rule:** Bet one unit on the match favourite in twelve divisions when its best soft price is above Pinnacle's fair odds.
- **Result:** Sharpe +0.47 and +9.2% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 47%; rejected.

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

## The result

Rejected, on one check: the deflated Sharpe ratio. The test was `uv run python scripts/backtest.py football-favourites-pinnacle-value-all-divisions --family`, run on 2000-08-11 to 2026-05-31, 6,312 match dates. Bets begin in 2012, when Pinnacle's prices enter the files, and end in May 2025. The rule placed 8,284 bets, against 1,152 for the parent. The rerun of the family changed no earlier verdict. All five trials are rejected.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +2.70% (t +2.30) | Random bets at the same prices: -7.13% (p 0.001). The favourite at the average price: -5.69%. The parent: -0.8% |
| Mean closing line value | +2.08% | 63.5% of 8,281 bets beat the closing line. The parent: +2.4% and 65.2% |
| Mean excess of the price over Pinnacle's fair odds | +1.85% | The parent: +1.8% |
| Bankroll return, a year | +9.2% | Bills: +1.9% |
| Bankroll Sharpe ratio | +0.47 | The parent: -0.06. `football-favourites-shin-consensus`: +0.43 |
| Max drawdown | -47.1% | The parent: -41.2% |
| Mean gross exposure | 1.31% | Gate floor: 1%. Time in market: 28.2% |
| Deflated Sharpe ratio | 0.415 | Level 0.95, over 5 trials. **Failed** |
| StepM, at a family-wise error of 10% | rejects 0 | Passed |
| Log score and Brier score | 1.0128 and 0.6068 | Pinnacle's closing price: 1.0095 and 0.6047. Failed, as expected for a pre-closing forecast |

A replay of the rule on the same matches gives the same 8,284 bets and the same +2.70%. The return per unit staked, with the t-statistic of the mean:

| Split | Bets | Return per unit staked |
| --- | --- | --- |
| To 2017 | 6,418 | +2.23% (t +1.68) |
| After 2017 | 1,866 | +4.32% (t +1.74) |
| Home favourites | 5,747 | +1.50% (t +1.10) |
| Away favourites | 2,537 | +5.44% (t +2.39) |
| Price 1.5 to 2 | 2,351 | +5.14% (t +2.92) |
| Price 2.5 and above | 2,049 | -0.28% (t -0.10) |
| Price above fair odds by 1% or less | 3,620 | +0.57% (t +0.33) |
| Price above fair odds by more than 6% | 345 | +17.55% (t +2.78) |

By division, 9 of the 12 return more than 0, and none of the 3 that lose is significant: SP1 -2.86% (762 bets, t -0.79), D2 -2.67% (523, t -0.55) and E3 -1.94% (1,056, t -0.55). The highest is I1, +9.46% (788, t +2.65). By bookmaker, Interwetten (IW) took 38% of the bets and returned +4.75% (3,132, t +2.63). William Hill returned +3.22% (1,466). Bet365, Bet&Win and Ladbrokes, which took 28% of the bets together, returned about 0.

- **The thesis held on every measure but one.** The return per unit staked is above 0, at t +2.30, and so is the closing line value. The rule beats random bets at the same prices and the favourite at the average price by far more than chance gives. More bets made the test strong enough to see the edge that the parent's 1,152 bets could not.
- **The edge grows with the excess over the fair odds.** Bets 1% or less above the fair odds return about 0. Bets more than 6% above return +17.6%. This is the pattern that the mechanism expects. It was not used to choose the rule: `min_edge` stays at 0, as in the parent.
- **The league ranges were not the source of the edge.** Without them, the return per unit staked rises from -0.8% to +2.7%. Spain loses again, as in every trial of the family, but Spain is now 9% of the bets.
- **It fails the deflated Sharpe ratio.** The DSR is 0.415 against 0.95. The bankroll's Sharpe ratio per match date, +0.036, is small, because the rule holds cash on 72% of the dates. And the family now has five trials, with the earlier ones' Sharpe ratios spread from -0.44 to +0.43. The tail exponent of the returns is 1.47, so the returns have heavy tails, and the errors from the kurtosis may not hold.
- **Few bets after 2017.** The bets fall from about 1,000 a season to 100 to 350. The files hold fewer soft bookmakers' prices in later seasons: 9 a match with Pinnacle's prices in 2012/13, 5 in 2018/19 and 3.4 in 2024/25. The return after 2017, +4.32%, is not lower than before.
- **No `after the source` check.** No source date is known, so the backtest has no split.

Refuted on its own terms, by the deflated Sharpe ratio only. The return per unit staked and the closing line value are above 0, as the thesis expected.

## What it did without

- **Fewer bookmakers.** The best price comes from football-data's 7 to 9 individual bookmakers, not the 30 to 40 in the market. More bookmakers would give more bets, mostly in the later seasons. The spec records this under `wanted`.
- **No Pinnacle after 22 July 2025.** The 2025/26 season has no bets.
- **Pinnacle's pre-closing price as the fair price.** A bet placed on Friday or Tuesday cannot use its closing price.
- **No stake limits or voided bets.** The test assumes that each soft bookmaker takes each bet at its quoted price. Interwetten took 38% of the bets. Soft bookmakers limit or close the accounts of bettors who beat the closing line, so a trader could not place most of these bets for long. The Betfair exchange's prices, under `wanted`, would test the rule at prices that do not limit winners.
- **No source dates.** Buchdahl's articles could not be read, so the backtest has no out-of-sample split.

## Literature issues

None opened. Buchdahl's articles are covered by the open issue #682, Angelini and De Angelis (2019) by `docs/literature/football-betting-efficiency.md`, and Štrumbelj (2014) by `docs/literature/shin-betting-odds.md`.
